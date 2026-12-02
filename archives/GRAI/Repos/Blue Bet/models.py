import numpy as np
import time
from sklearn.linear_model import LinearRegression, Ridge, Lasso, ElasticNet
from sklearn.svm import SVR
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, AdaBoostRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.tree import DecisionTreeRegressor
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
try: import xgboost as xgb
except: xgb = None
try: import lightgbm as lgb
except: lgb = None
try: import catboost as cb
except: cb = None

RS = 42

def get_models():
    m = {
        'LinearRegression': LinearRegression(),
        'Ridge': Ridge(alpha=1.0, random_state=RS),
        'Lasso': Lasso(alpha=0.1, max_iter=2000, random_state=RS),
        'ElasticNet': ElasticNet(alpha=0.1, l1_ratio=0.5, max_iter=2000, random_state=RS),
        'KNN': KNeighborsRegressor(n_neighbors=3),
        'SVR_linear': SVR(kernel='linear', C=1.0, cache_size=500),
        'SVR_rbf': SVR(kernel='rbf', C=1.0, gamma='scale', cache_size=500),
        'DecisionTree': DecisionTreeRegressor(max_depth=10, min_samples_leaf=5, random_state=RS),
        'RandomForest': RandomForestRegressor(n_estimators=150, max_depth=10, random_state=RS, n_jobs=-1),
        'AdaBoost': AdaBoostRegressor(n_estimators=100, learning_rate=1.0, random_state=RS),
        'GradientBoosting': GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, max_depth=3, random_state=RS),
    }
    if xgb: m['XGBoost'] = xgb.XGBRegressor(n_estimators=100, learning_rate=0.15, max_depth=3, random_state=RS, n_jobs=-1, objective='reg:squarederror')
    if lgb: m['LightGBM'] = lgb.LGBMRegressor(n_estimators=100, learning_rate=0.15, max_depth=-1, random_state=RS, n_jobs=-1, verbosity=-1)
    if cb: m['CatBoost'] = cb.CatBoostRegressor(iterations=100, learning_rate=0.15, depth=6, random_state=RS, verbose=0, thread_count=-1)
    return m

def get_svr_poly_models():
    return {
        'SVR_poly2': SVR(kernel='poly', degree=2, gamma='scale', coef0=0.7, C=1.5, epsilon=0.001),
        'SVR_poly3': SVR(kernel='poly', degree=3, gamma='scale', coef0=0.7, C=1.5, epsilon=0.001),
        'SVR_poly4': SVR(kernel='poly', degree=4, gamma='scale', coef0=0.7, C=1.5, epsilon=0.001),
        'SVR_poly5': SVR(kernel='poly', degree=5, gamma='scale', coef0=0.7, C=1.5, epsilon=0.001),
    }

def evaluate_model(model, X_train, y_train, X_test, y_test):
    t0 = time.time(); model.fit(X_train, y_train); fit_time = time.time() - t0
    t0 = time.time(); y_pred = model.predict(X_test); pred_time = time.time() - t0
    return {
        'R2': r2_score(y_test, y_pred), 'MAE': mean_absolute_error(y_test, y_pred),
        'RMSE': np.sqrt(mean_squared_error(y_test, y_pred)),
        'Fit_Time': fit_time, 'Predict_Time': pred_time,
    }

if __name__ == '__main__':
    models = get_models()
    assert len(models) >= 11
    assert 'RandomForest' in models
    poly = get_svr_poly_models()
    assert len(poly) == 4
    print(f'OK: {len(models)} models + {len(poly)} SVR poly variants')
