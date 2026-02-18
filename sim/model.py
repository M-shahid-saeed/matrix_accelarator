# model.py - The Golden Reference
import numpy as np

def model_matrix_mult(mat_A, mat_B):
    """
    Ye function wahi kaam karta hai jo Hardware ko karna chahiye.
    Input:  2x 4x4 Matrices (List or Numpy Array)
    Output: 1x 4x4 Matrix (Result)
    """
    # Python magic: Matrix Multiplication in 1 line
    return np.matmul(mat_A, mat_B)
