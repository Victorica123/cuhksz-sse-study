import numpy as np
from scipy.sparse import diags

class SimilarityComputation:
    
    def compute_degree_matrices(self, R):
        # Binary entries: the squared norm is the number of watched shows.
        P = diags(R.sum(axis=1))
        Q = diags(R.sum(axis=0))
        return P, Q

    @staticmethod
    def inverse_sqrt(degrees):
        return np.divide(1.0, np.sqrt(degrees),
                         out=np.zeros_like(degrees, dtype=float),
                         where=degrees > 0)
    
    def compute_user_similarity_matrix(self, R, P, user_idx=None):
        normalized = R * self.inverse_sqrt(P.diagonal())[:, None]
        # For Alex, only one row of the full similarity matrix is needed.
        if user_idx is not None:
            return normalized[user_idx] @ normalized.T
        return normalized @ normalized.T
    
    def compute_item_similarity_matrix(self, R, Q):
        normalized = R * self.inverse_sqrt(Q.diagonal())[None, :]
        return normalized.T @ normalized
