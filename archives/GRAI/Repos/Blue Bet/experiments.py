import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, RobustScaler, MinMaxScaler
from sklearn.decomposition import PCA
from sklearn.metrics import r2_score, mean_squared_error

SCALERS = {'None': None, 'Standard': StandardScaler(), 'Robust': RobustScaler(), 'MinMax': MinMaxScaler()}

def split_data(df, target, test_size=0.2, random_state=42):
    X, y = df.drop(columns=[target]), df[target]
    X_num = X.select_dtypes(include=np.number)
    X_train, X_test, y_train, y_test = train_test_split(X_num, y, test_size=test_size, random_state=random_state)
    if X_train.isnull().sum().sum() > 0:
        med = X_train.median(); X_train = X_train.fillna(med); X_test = X_test.fillna(med)
    return X_train, X_test, y_train, y_test, X_num.columns.tolist()

def run_experiments(X_train, X_test, y_train, y_test, scalers, pca_options, model_class, model_params, random_state=42):
    results = []
    for sname, scaler in scalers.items():
        Xtr, Xte = X_train.copy(), X_test.copy()
        if scaler:
            try: Xtr, Xte = scaler.fit_transform(Xtr), scaler.transform(Xte)
            except: continue
        for n_comp in pca_options:
            if n_comp is not None:
                if isinstance(n_comp, int) and n_comp > Xtr.shape[1]: continue
                try:
                    pca = PCA(n_components=n_comp, random_state=random_state)
                    Xtr_p, Xte_p = pca.fit_transform(Xtr), pca.transform(Xte)
                except:
                    results.append(dict(Scaler=sname, PCA=n_comp, R2=np.nan, RMSE=np.nan)); continue
            else:
                Xtr_p, Xte_p = Xtr, Xte
            model = model_class(**model_params)
            try:
                model.fit(Xtr_p, y_train)
                y_pred = model.predict(Xte_p)
                results.append(dict(Scaler=sname, PCA='None' if n_comp is None else n_comp, R2=r2_score(y_test, y_pred), RMSE=np.sqrt(mean_squared_error(y_test, y_pred))))
            except:
                results.append(dict(Scaler=sname, PCA='None' if n_comp is None else n_comp, R2=np.nan, RMSE=np.nan))
    return results

def display_results(results, n_top=10, output_file=None):
    if not results: return
    df = pd.DataFrame(results).dropna(subset=['R2', 'RMSE']).sort_values('R2', ascending=False).reset_index(drop=True)
    print(df.head(n_top).to_string())
    if output_file:
        df.to_csv(output_file, index=False)
        print(f'Saved: {output_file}')

def main_experiments(df, target, model_class, model_params, output_file=None, acp_min=2, test_size=0.2, random_state=42):
    X_train, X_test, y_train, y_test, _ = split_data(df, target, test_size, random_state)
    max_p = X_train.shape[1]
    acp_min = max(1, min(acp_min, max_p))
    pca_options = [None] + list(range(acp_min, max_p + 1))
    results = run_experiments(X_train, X_test, y_train, y_test, SCALERS, pca_options, model_class, model_params, random_state)
    display_results(results, output_file=output_file)
    return results

if __name__ == '__main__':
    np.random.seed(42)
    df = pd.DataFrame(np.random.randn(100, 6), columns=[f'f{i}' for i in range(6)])
    df['target'] = df['f0'] * 2 + np.random.randn(100) * 0.1
    from sklearn.ensemble import RandomForestRegressor
    r = main_experiments(df, 'target', RandomForestRegressor, {'n_estimators': 50, 'max_depth': 5, 'random_state': 42, 'n_jobs': -1})
    assert len(r) > 0
    print(f'OK: {len(r)} experiment combinations')
