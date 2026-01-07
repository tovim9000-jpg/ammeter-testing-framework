"""
Accuracy Assessment Module
Compares measurements across different ammeter types to determine relative accuracy
"""
import numpy as np
from typing import Dict, List
from scipy import stats


class AccuracyAssessor:
    """Assesses and compares accuracy across different ammeter types"""
    
    def __init__(self, config: Dict):
        """
        Initialize the accuracy assessor
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
    
    def compare_ammeters(self, all_results: Dict) -> Dict:
        """
        Compare measurements from different ammeter types
        
        Args:
            all_results: Dictionary with results from all ammeter types
            
        Returns:
            Comparison analysis dictionary
        """
        # Extract measurement values for each ammeter
        ammeter_data = {}
        for ammeter_type, result in all_results.items():
            if "error" not in result and "measurements" in result:
                values = [m["value"] for m in result["measurements"]]
                ammeter_data[ammeter_type] = values
        
        if len(ammeter_data) < 2:
            return {"error": "Need at least 2 ammeter types for comparison"}
        
        comparison = {
            "statistical_comparison": self._statistical_comparison(ammeter_data),
            "consistency_analysis": self._consistency_analysis(ammeter_data),
            "precision_ranking": self._precision_ranking(ammeter_data),
            "correlation_analysis": self._correlation_analysis(ammeter_data)
        }
        
        return comparison
    
    def _statistical_comparison(self, ammeter_data: Dict[str, List[float]]) -> Dict:
        """Compare statistical metrics across ammeters"""
        comparison = {}
        
        for ammeter_type, values in ammeter_data.items():
            comparison[ammeter_type] = {
                "mean": float(np.mean(values)),
                "std_dev": float(np.std(values)),
                "cv": float(np.std(values) / np.mean(values)) if np.mean(values) != 0 else 0,  # Coefficient of Variation
                "range": float(np.max(values) - np.min(values)),
                "iqr": float(np.percentile(values, 75) - np.percentile(values, 25))
            }
        
        return comparison
    
    def _consistency_analysis(self, ammeter_data: Dict[str, List[float]]) -> Dict:
        """Analyze consistency of measurements"""
        consistency = {}
        
        for ammeter_type, values in ammeter_data.items():
            # Lower coefficient of variation indicates higher consistency
            mean_val = np.mean(values)
            std_val = np.std(values)
            cv = std_val / mean_val if mean_val != 0 else float('inf')
            
            consistency[ammeter_type] = {
                "coefficient_of_variation": float(cv),
                "consistency_score": float(1.0 / (1.0 + cv)) if cv != float('inf') else 0.0,
                "relative_std": float(std_val / mean_val * 100) if mean_val != 0 else 0.0
            }
        
        return consistency
    
    def _precision_ranking(self, ammeter_data: Dict[str, List[float]]) -> List[Dict]:
        """Rank ammeters by precision (lower std dev = higher precision)"""
        rankings = []
        
        for ammeter_type, values in ammeter_data.items():
            std_dev = np.std(values)
            mean_val = np.mean(values)
            cv = std_dev / mean_val if mean_val != 0 else float('inf')
            
            rankings.append({
                "ammeter_type": ammeter_type,
                "std_dev": float(std_dev),
                "coefficient_of_variation": float(cv),
                "precision_score": float(1.0 / (1.0 + cv)) if cv != float('inf') else 0.0
            })
        
        # Sort by precision score (higher is better)
        rankings.sort(key=lambda x: x["precision_score"], reverse=True)
        
        return rankings
    
    def _correlation_analysis(self, ammeter_data: Dict[str, List[float]]) -> Dict:
        """Analyze correlation between ammeter measurements"""
        correlation_matrix = {}
        ammeter_types = list(ammeter_data.keys())
        
        # Find minimum length to align data
        min_length = min(len(values) for values in ammeter_data.values())
        
        # Align data to same length
        aligned_data = {
            atype: values[:min_length] 
            for atype, values in ammeter_data.items()
        }
        
        # Calculate pairwise correlations
        for i, type1 in enumerate(ammeter_types):
            for type2 in ammeter_types[i+1:]:
                if len(aligned_data[type1]) == len(aligned_data[type2]):
                    corr, p_value = stats.pearsonr(
                        aligned_data[type1], 
                        aligned_data[type2]
                    )
                    key = f"{type1}_vs_{type2}"
                    correlation_matrix[key] = {
                        "correlation": float(corr),
                        "p_value": float(p_value),
                        "significant": p_value < 0.05
                    }
        
        return correlation_matrix

