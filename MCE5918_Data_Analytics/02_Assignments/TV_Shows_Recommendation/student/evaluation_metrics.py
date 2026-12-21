import numpy as np
import matplotlib.pyplot as plt

class RecommendationEvaluator:
    
    def __init__(self):
        pass
    
    def analyze_recommendations(self, uu_recommendations, ii_recommendations):
        uu_shows = set([show_name for _, _, show_name in uu_recommendations])
        ii_shows = set([show_name for _, _, show_name in ii_recommendations])
        overlap = uu_shows.intersection(ii_shows)
        
        print(f"User-User recommendations: {len(uu_shows)}")
        print(f"Item-Item recommendations: {len(ii_shows)}")
        print(f"Overlap: {len(overlap)}")
        print(f"Unique to User-User: {len(uu_shows - ii_shows)}")
        print(f"Unique to Item-Item: {len(ii_shows - uu_shows)}")
        
        if overlap:
            print("Common recommendations:")
            for show in sorted(overlap):
                print(f"  - {show}")
        
        return overlap
    
    def plot_scores(self, uu_recommendations, ii_recommendations):
        uu_scores = [score for _, score, _ in uu_recommendations]
        ii_scores = [score for _, score, _ in ii_recommendations]
        
        fig, axes = plt.subplots(1, 2, figsize=(10, 4))
        # Scores from the two methods have different scales.
        for ax, scores, title in zip(axes, [uu_scores, ii_scores],
                                     ['User-User CF', 'Item-Item CF']):
            ax.bar(range(1, len(scores) + 1), scores, color='steelblue')
            ax.set(xlabel='Recommendation rank', ylabel='Raw score', title=title)
            ax.set_xticks(range(1, len(scores) + 1))
        fig.tight_layout()
        plt.show()
    
    def validate_requirements(self, uu_max_score, ii_max_score):
        uu_pass = uu_max_score > 900
        ii_pass = ii_max_score > 31
        
        print(f"User-User CF max score: {uu_max_score:.2f} (requirement: > 900) {'PASS' if uu_pass else 'FAIL'}")
        print(f"Item-Item CF max score: {ii_max_score:.2f} (requirement: > 31) {'PASS' if ii_pass else 'FAIL'}")
        
        if uu_pass and ii_pass:
            print("All requirements passed!")
        else:
            print("Some requirements failed.")
        
        return uu_pass and ii_pass
