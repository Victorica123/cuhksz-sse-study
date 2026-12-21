from pathlib import Path
import json
import os
import sys
import nbformat as nbf
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding='utf-8')
WORK = ROOT / 'student'
os.environ['JUPYTER_PATH'] = str(ROOT / '.venv' / 'share' / 'jupyter')
md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell

nb = nbf.v4.new_notebook(cells=[
md('# TV Shows Recommendation\nLuo Xi | 226010036 | MCE5918\n\n'
   'User-user and item-item collaborative filtering using cosine similarity. '
   'Scores are the unnormalized sums specified in the assignment.'),
code('''import numpy as np
import matplotlib.pyplot as plt
from tv_recommendation import TVRecommendationEngine
from evaluation_metrics import RecommendationEvaluator
engine = TVRecommendationEngine()
evaluator = RecommendationEvaluator()'''),
md('## 1. Load the data and hide the first 100 entries'),
code('''engine.load_data('data/user-shows.txt', 'data/shows.txt')
ALEX_USER_ID = 499
missing_indices = np.arange(100)
hidden_original = engine.R[ALEX_USER_ID, missing_indices].copy()
engine.R[ALEX_USER_ID, missing_indices] = 0
engine.preprocess_data()
print('Users x shows:', engine.R.shape)
print('Number of show names:', len(engine.show_names))
print('Watched entries:', int(engine.R.sum()))
print(f'Density: {engine.R.mean():.4%}')
print('Alex: observed watched shows =', int(engine.R[ALEX_USER_ID].sum()))
print('Alex: positive entries in the supplied first 100 =', int(hidden_original.sum()))
print('P shape:', engine.P.shape, '| Q shape:', engine.Q.shape)
print('P[499,499] =', engine.P.diagonal()[499])
print('Zero-degree users:', int(np.sum(engine.P.diagonal() == 0)))
print('Zero-degree items:', int(np.sum(engine.Q.diagonal() == 0)))
assert engine.R.shape == (9985, 563)
assert len(engine.show_names) == 563
assert np.all(engine.R[ALEX_USER_ID, :100] == 0)'''),
md('The supplied first 100 entries are already zero. Their original watch labels '
   'are unavailable, so I do not treat these zeroes as held-out ground truth. '
   'I apply the required masking before calculating degrees and similarities.'),
md('## 2. Check the matrix formulas on a small example\n'
   'For binary R, the row/column sums are squared norms. '
   'Thus S_U = P^(-1/2) R R^T P^(-1/2), and '
   'S_I = Q^(-1/2) R^T R Q^(-1/2). '
   'The corresponding score matrices are S_U R and R S_I.'),
code('''toy = np.array([[1., 1., 0.], [1., 0., 1.], [0., 0., 0.]])
sc = engine.sim_computer
p, q = sc.compute_degree_matrices(toy)
su = sc.compute_user_similarity_matrix(toy, p)
si = sc.compute_item_similarity_matrix(toy, q)
print('Toy user similarity:')
print(np.round(su, 4))
print('Toy item similarity:')
print(np.round(si, 4))
np.testing.assert_allclose(su, [[1, .5, 0], [.5, 1, 0], [0, 0, 0]], atol=1e-12)
np.testing.assert_allclose(si, [[1, 1/np.sqrt(2), 1/np.sqrt(2)],
                              [1/np.sqrt(2), 1, 0],
                              [1/np.sqrt(2), 0, 1]], atol=1e-12)
np.testing.assert_allclose(sc.compute_user_similarity_matrix(toy, p, 0), su[0])
print('Full-matrix, selected-row and zero-degree checks passed.')'''),
md('## 3. User-user collaborative filtering\n'
   'I compute Alex\'s row of S_U and multiply it by R. '
   'This gives exactly the needed row of S_U R without allocating '
   'a 9985 x 9985 dense similarity matrix.'),
code('''uu_scores = engine.user_user_collaborative_filtering(ALEX_USER_ID, missing_indices)
uu_recommendations = engine.get_top_recommendations(uu_scores, missing_indices, 5)
print('User-User CF:')
for rank, (idx, score, name) in enumerate(uu_recommendations, 1):
    print(f'{rank}. [{idx:2d}] {name}: {score:.6f}')'''),
md('## 4. Item-item collaborative filtering\n'
   'I compute the 563 x 563 item similarity matrix and multiply '
   'Alex\'s interaction row by it. Only indices 0 through 99 are ranked.'),
code('''ii_scores = engine.item_item_collaborative_filtering(ALEX_USER_ID, missing_indices)
ii_recommendations = engine.get_top_recommendations(ii_scores, missing_indices, 5)
print('Item-Item CF:')
for rank, (idx, score, name) in enumerate(ii_recommendations, 1):
    print(f'{rank}. [{idx:2d}] {name}: {score:.6f}')'''),
md('## 5. Compare the results'),
code('''overlap = evaluator.analyze_recommendations(uu_recommendations, ii_recommendations)
uu_max_score = float(uu_scores[missing_indices].max())
ii_max_score = float(ii_scores[missing_indices].max())
passed = evaluator.validate_requirements(uu_max_score, ii_max_score)
assert passed
for recs in [uu_recommendations, ii_recommendations]:
    assert len(recs) == 5
    assert all(0 <= idx < 100 for idx, _, _ in recs)
    assert all(recs[i][1] >= recs[i+1][1] for i in range(4))
assert np.isfinite(uu_scores).all() and np.isfinite(ii_scores).all()
print(f'Candidate set: 0-99 | Top-5 overlap: {len(overlap)}/5')
evaluator.plot_scores(uu_recommendations, ii_recommendations)'''),
md('## 6. Short discussion\n'
   'Both methods combine similar viewing patterns, but they normalize at different '
   'places. User-user CF weights other users; item-item CF weights the shows Alex '
   'has watched. Their raw scores have different scales, so a larger user-user score '
   'does not establish better recommendation quality. The score thresholds are sanity '
   'checks, not accuracy measurements. Precision or recall would require real hidden '
   'labels. I use all neighbors as specified and do not add a top-k neighbor cutoff.'),
code('''import json
results = {
    'shape': list(engine.R.shape),
    'interactions': int(engine.R.sum()),
    'density': float(engine.R.mean()),
    'alex_degree': int(engine.R[ALEX_USER_ID].sum()),
    'hidden_positive_count': int(hidden_original.sum()),
    'user_user': [(int(i), float(s), n) for i, s, n in uu_recommendations],
    'item_item': [(int(i), float(s), n) for i, s, n in ii_recommendations],
    'overlap': sorted(overlap),
    'sanity_checks_passed': bool(passed)
}
with open('results.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print('Saved results.json')''')
])
nb.metadata.kernelspec = {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}
nb.metadata.language_info = {'name': 'python', 'version': '3.12'}
NotebookClient(nb, timeout=180, kernel_name='python3',
               resources={'metadata': {'path': str(WORK)}}).execute()
nbf.write(nb, WORK / 'TVShowsRecommendation.ipynb')
for cell in nb.cells:
    for out in cell.get('outputs', []):
        if out.output_type == 'stream':
            print(out.text)
