import numpy as np
import pandas as pd
import time, warnings, traceback
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, RobustScaler, MinMaxScaler
from sklearn.decomposition import PCA
from sklearn.feature_selection import RFE
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

warnings.filterwarnings('ignore')

SHAP_OK = False
try: import shap; SHAP_OK = True
except: pass

def _save_csv(results, prefix):
    for key in ['run_info', 'metrics', 'mdi_importance', 'shap_summary', 'worst_residuals']:
        v = results.get(key)
        if isinstance(v, pd.DataFrame) and not v.empty:
            v.to_csv(f'{prefix}_{key}.csv', index=False)
        elif key == 'run_info' and isinstance(v, dict):
            pd.DataFrame([v]).to_csv(f'{prefix}_run_info.csv', index=False)

def run_pipeline(df, target, scaler_type='Standard', pca_comp=None, test_size=0.2, random_state=42,
                 rfe_ratio=0.6, rf_params=None, output_prefix='pipeline', run_shap=True, n_worst=20):
    rf_params = rf_params or {'n_estimators': 150, 'max_depth': 10, 'n_jobs': -1}
    results = dict(run_info=dict(target=target, scaler=scaler_type, pca=pca_comp, rfe_ratio=rfe_ratio, rf_params=str(rf_params)))
    t_start = time.time()

    # 1. Split
    df_c = df.dropna(subset=[target])
    X = df_c.drop(target, axis=1).select_dtypes(include=np.number)
    y = df_c[target]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=random_state)
    if X_train.isnull().sum().sum() > 0:
        med = X_train.median(); X_train = X_train.fillna(med); X_test = X_test.fillna(med)
    feat_names = X.columns.tolist()
    test_idx = X_test.index
    results.update(y_train=y_train, y_test=y_test, test_original_indices=test_idx)

    # 2. Scale + PCA
    scaler = {'Standard': StandardScaler(), 'Robust': RobustScaler(), 'MinMax': MinMaxScaler(), 'None': None}.get(scaler_type, None)
    if scaler and scaler_type.lower() != 'none':
        Xtr = scaler.fit_transform(X_train); Xte = scaler.transform(X_test)
    else:
        Xtr, Xte = X_train.values, X_test.values
    if pca_comp is not None:
        pca = PCA(n_components=pca_comp, random_state=random_state)
        Xtr = pca.fit_transform(Xtr); Xte = pca.transform(Xte)
        feat_names = [f'PC{i}' for i in range(Xtr.shape[1])]
    results['run_info']['n_features_pre_rfe'] = Xtr.shape[1]

    # 3. RFE
    if rfe_ratio and 0 < rfe_ratio < 1.0 and Xtr.shape[1] > 1:
        n_sel = max(1, int(Xtr.shape[1] * rfe_ratio))
        rfe = RFE(RandomForestRegressor(n_estimators=150, max_depth=10, random_state=random_state, n_jobs=-1), n_features_to_select=n_sel)
        try:
            rfe.fit(Xtr, y_train)
            mask = rfe.support_
            if mask.sum() > 0:
                Xtr = rfe.transform(Xtr); Xte = rfe.transform(Xte)
                feat_names = [f for f, s in zip(feat_names, mask) if s]
                results['rfe_object'] = rfe
                results['run_info']['rfe_used'] = True
        except:
            results['run_info']['rfe_used'] = False
    results['run_info']['n_features_final'] = Xtr.shape[1]

    # 4. Train
    model = RandomForestRegressor(random_state=random_state, **rf_params)
    model.fit(Xtr, y_train)
    results['model'] = model

    # 5. Evaluate
    for name, Xd, yd in [('Train', Xtr, y_train), ('Test', Xte, y_test)]:
        yp = model.predict(Xd)
        results.setdefault('metrics', {})[name] = dict(
            R2=r2_score(yd, yp), MAE=mean_absolute_error(yd, yp),
            RMSE=np.sqrt(mean_squared_error(yd, yp)))

    # 6. Residuals
    yp_test = model.predict(Xte)
    resid = pd.Series(y_test.values - yp_test, index=test_idx, name='Residual')
    print(f'Residuals: min={resid.min():.4f}, mean={resid.mean():.4f}, max={resid.max():.4f}')
    if n_worst > 0:
        abs_r = resid.abs().sort_values(ascending=False)
        worst_idx = abs_r.head(n_worst).index
        yps = pd.Series(yp_test, index=test_idx)
        wdf = pd.DataFrame(dict(Actual=y_test.loc[worst_idx], Predicted=yps.loc[worst_idx], Residual=resid.loc[worst_idx], AbsResidual=abs_r.head(n_worst))).reset_index()
        wdf = wdf.join(df.loc[worst_idx].reset_index(drop=True))
        results['worst_residuals'] = wdf
    results['y_test_pred'] = yp_test
    results['residuals'] = resid

    # 7. MDI Importance
    if hasattr(model, 'feature_importances_'):
        imp = model.feature_importances_
        imp_df = pd.DataFrame(dict(Feature=feat_names, Importance=imp)).sort_values('Importance', ascending=False).reset_index(drop=True)
        imp_df['CumImportance'] = np.cumsum(imp_df['Importance']) / imp_df['Importance'].sum()
        results['mdi_importance'] = imp_df
        cum = np.insert(imp_df['CumImportance'].values, 0, 0)
        gini = np.clip(1 - 2 * np.trapezoid(cum, np.linspace(0, 1, len(imp_df) + 1)), 0, 1)
        results['run_info']['gini'] = gini
        print(f'MDI Gini: {gini:.4f}')

    # 8. SHAP
    if run_shap and SHAP_OK and Xte.shape[1] > 0:
        try:
            Xte_df = pd.DataFrame(Xte, columns=feat_names, index=test_idx)
            explainer = shap.TreeExplainer(model)
            shap_vals = explainer.shap_values(Xte_df)
            shap_df = pd.DataFrame(shap_vals, columns=feat_names, index=test_idx)
            results['shap_values'] = shap_df
            mas = np.abs(shap_vals).mean(axis=0)
            results['shap_summary'] = pd.DataFrame(dict(Feature=feat_names, MeanAbsSHAP=mas)).sort_values('MeanAbsSHAP', ascending=False).reset_index(drop=True)
            results['run_info']['shap_expected'] = explainer.expected_value
            print(f'SHAP: {len(feat_names)} features analyzed')
        except Exception as e:
            print(f'SHAP error: {e}')

    results['run_info']['duration'] = round(time.time() - t_start, 2)
    _save_csv(results, output_prefix)
    print(f'Pipeline done in {results["run_info"]["duration"]}s')
    return results

if __name__ == '__main__':
    np.random.seed(42)
    df = pd.DataFrame(np.random.randn(300, 8), columns=[f'f{i}' for i in range(8)])
    df['target'] = df['f0'] * 3 + df['f1'] * 0.7 - df['f2'] * 0.5 + np.random.randn(300) * 0.2
    r = run_pipeline(df, 'target', output_prefix='test_pipeline')
    assert 'model' in r and 'metrics' in r
    assert r['metrics']['Test']['R2'] > 0.5
    assert 'mdi_importance' in r
    print(f'OK: pipeline produced {len(r)} result keys')
