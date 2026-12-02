import numpy as np
import pandas as pd
import warnings
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from models import get_models, evaluate_model

warnings.filterwarnings('ignore')

def overview_models(df, target):
    models = get_models()
    X, y = df.drop(columns=[target]), df[target]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train); X_test = scaler.transform(X_test)
    results = []
    for name, model in models.items():
        try:
            r = evaluate_model(model, X_train, y_train, X_test, y_test)
            r['Model'] = name; results.append(r)
        except Exception as e:
            print(f'{name}: {e}')
            results.append(dict(Model=name, R2=np.nan, MAE=np.nan, RMSE=np.nan, Fit_Time=np.nan, Predict_Time=np.nan))
    results_df = pd.DataFrame(results).sort_values('R2', ascending=False).reset_index(drop=True)
    print(results_df.to_string())
    return results_df

if __name__ == '__main__':
    np.random.seed(42)
    df = pd.DataFrame(np.random.randn(200, 5), columns=[f'f{i}' for i in range(5)])
    df['target'] = df['f0'] * 2 + df['f1'] * 0.5 + np.random.randn(200) * 0.1
    r = overview_models(df, 'target')
    assert 'R2' in r.columns and 'RMSE' in r.columns
    assert r.iloc[0]['Model'] is not None
    print(f'OK: {len(r)} models ranked')
