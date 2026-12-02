import numpy as np
import pandas as pd
import time, os, warnings, joblib
from sklearn.model_selection import RandomizedSearchCV, GridSearchCV, KFold, train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

warnings.filterwarnings('ignore')

def evaluate(estimator, X_test, y_test):
    yp = estimator.predict(X_test)
    return dict(r2=r2_score(y_test, yp), rmse=np.sqrt(mean_squared_error(y_test, yp)), mae=mean_absolute_error(y_test, yp))

def tune(X, y, param_search, search_type='random', cv=5, scoring='r2', n_iter=50, random_state=42, **kwargs):
    model = RandomForestRegressor(random_state=random_state, n_jobs=-1)
    cv_strat = KFold(n_splits=cv, shuffle=True, random_state=random_state)
    if search_type == 'random':
        search = RandomizedSearchCV(model, param_search, n_iter=n_iter, cv=cv_strat, scoring=scoring, n_jobs=-1, random_state=random_state, return_train_score=True, **kwargs)
    else:
        search = GridSearchCV(model, param_search, cv=cv_strat, scoring=scoring, n_jobs=-1, return_train_score=True, **kwargs)
    t0 = time.time(); search.fit(X, y)
    return search, time.time() - t0

def tune_on_preprocessed(X_train, X_test, y_train, y_test, param_search, search_type='random', cv=5, scoring='r2', n_iter=50, random_state=42, output_dir='tune_output', feature_names=None):
    os.makedirs(output_dir, exist_ok=True)
    search, elapsed = tune(X_train, y_train, param_search, search_type, cv, scoring, n_iter, random_state)
    best = search.best_estimator_
    test_scores = evaluate(best, X_test, y_test)
    pd.DataFrame(search.cv_results_).sort_values('rank_test_score').to_csv(f'{output_dir}/cv_results.csv', index=False)
    with open(f'{output_dir}/best_params.txt', 'w') as f:
        f.write(f'Search: {search_type}, CV={cv}, Scoring={scoring}, Time={elapsed:.2f}s\n')
        f.write(f'Best CV score: {search.best_score_:.4f}\n')
        for k, v in search.best_params_.items(): f.write(f'  {k}: {v}\n')
        f.write(f'Test scores: {test_scores}\n')
    joblib.dump(best, f'{output_dir}/best_model.joblib')
    if hasattr(best, 'feature_importances_') and feature_names:
        imp = pd.DataFrame(dict(Feature=feature_names[:len(best.feature_importances_)], Importance=best.feature_importances_)).sort_values('Importance', ascending=False)
        imp.to_csv(f'{output_dir}/feature_importances.csv', index=False)
        print(f'Top features: {imp.head(5).to_string()}')
    print(f'Best CV: {search.best_score_:.4f}, Test: {test_scores}')
    return best, test_scores, search

if __name__ == '__main__':
    from sklearn.datasets import make_regression
    X, y = make_regression(n_samples=300, n_features=10, noise=0.1, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    param_grid = {'n_estimators': [50, 100, 200], 'max_depth': [3, 5, 10, None], 'min_samples_leaf': [1, 2, 5]}
    best, scores, search = tune_on_preprocessed(X_train, X_test, y_train, y_test, param_grid, 'grid', cv=3, output_dir='test_tune', feature_names=[f'f{i}' for i in range(10)])
    assert best is not None and scores['r2'] > 0.5
    param_dist = {'n_estimators': [50, 100, 200, 300], 'max_depth': [3, 5, 10, None]}
    best2, scores2, search2 = tune_on_preprocessed(X_train, X_test, y_train, y_test, param_dist, 'random', cv=3, n_iter=5, output_dir='test_tune_random')
    assert best2 is not None
    print(f'OK: Grid R2={scores["r2"]:.4f}, Random R2={scores2["r2"]:.4f}')
