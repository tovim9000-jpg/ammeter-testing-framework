import matplotlib.pyplot as plt
import seaborn as sns
from typing import List, Dict
import os

# Set style for better-looking plots
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)


class DataVisualizer:
    """Creates visualizations of measurement data"""
    
    def __init__(self, config: Dict):
        """
        Initialize the visualizer
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.plot_types = config.get("analysis", {}).get("visualization", {}).get("plot_types", ["time_series"])
        
    def create_visualizations(self, measurements: List[Dict], test_id: str, ammeter_type: str):
        """
        Create various visualizations of the measurement data
        
        Args:
            measurements: List of measurement dictionaries
            test_id: Unique test identifier
            ammeter_type: Type of ammeter
        """
        if not measurements:
            print("Warning: No measurements to visualize")
            return
        
        values = [m["value"] for m in measurements]
        timestamps = [m["timestamp"] for m in measurements]
        
        # Create results directory
        save_dir = os.path.join(
            self.config["result_management"]["save_path"],
            "plots",
            test_id
        )
        os.makedirs(save_dir, exist_ok=True)

        for plot_type in self.plot_types:
            try:
                plt.figure(figsize=(12, 6))
                
                if plot_type == "time_series":
                    self._create_time_series(timestamps, values, ammeter_type)
                elif plot_type == "histogram":
                    self._create_histogram(values, ammeter_type)
                elif plot_type == "box_plot":
                    self._create_box_plot(values, ammeter_type)
                elif plot_type == "distribution":
                    self._create_distribution_plot(values, ammeter_type)
                else:
                    print(f"Warning: Unknown plot type: {plot_type}")
                    continue
                
                plot_path = os.path.join(save_dir, f"{plot_type}.png")
                plt.tight_layout()
                plt.savefig(plot_path, dpi=150, bbox_inches='tight')
                plt.close()
                print(f"Saved {plot_type} plot to {plot_path}")
                
            except Exception as e:
                print(f"Error creating {plot_type} plot: {str(e)}")
                plt.close()

    def _create_time_series(self, timestamps, values, ammeter_type):
        """Create time series plot of measurements"""
        relative_times = [t - timestamps[0] for t in timestamps]
        plt.plot(relative_times, values, '-o', alpha=0.6, markersize=4, linewidth=1.5)
        plt.title(f'Current Measurement Time Series - {ammeter_type.upper()}', fontsize=14, fontweight='bold')
        plt.xlabel('Time (seconds)', fontsize=12)
        plt.ylabel('Current (A)', fontsize=12)
        plt.grid(True, alpha=0.3)
        
        # Add statistics text
        mean_val = sum(values) / len(values)
        plt.axhline(y=mean_val, color='r', linestyle='--', alpha=0.5, label=f'Mean: {mean_val:.4f} A')
        plt.legend()

    def _create_histogram(self, values, ammeter_type):
        """Create histogram of measurements"""
        sns.histplot(values, kde=True, bins=30)
        plt.title(f'Measurement Distribution - {ammeter_type.upper()}', fontsize=14, fontweight='bold')
        plt.xlabel('Current (A)', fontsize=12)
        plt.ylabel('Frequency', fontsize=12)
        plt.grid(True, alpha=0.3)

    def _create_box_plot(self, values, ammeter_type):
        """Create box plot of measurements"""
        plt.boxplot(values, vert=True, patch_artist=True,
                    boxprops=dict(facecolor='lightblue', alpha=0.7))
        plt.title(f'Measurement Box Plot - {ammeter_type.upper()}', fontsize=14, fontweight='bold')
        plt.ylabel('Current (A)', fontsize=12)
        plt.xticks([1], [ammeter_type.upper()])
        plt.grid(True, alpha=0.3, axis='y')
        
        # Add statistics
        q1 = sorted(values)[len(values)//4]
        median = sorted(values)[len(values)//2]
        q3 = sorted(values)[3*len(values)//4]
        plt.text(1.1, median, f'Median: {median:.4f} A', 
                verticalalignment='center', fontsize=10)

    def _create_distribution_plot(self, values, ammeter_type):
        """Create combined distribution plot"""
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        
        # Histogram with KDE
        axes[0].hist(values, bins=30, density=True, alpha=0.7, edgecolor='black')
        sns.kdeplot(values, ax=axes[0], color='red', linewidth=2)
        axes[0].set_title(f'Probability Distribution - {ammeter_type.upper()}')
        axes[0].set_xlabel('Current (A)')
        axes[0].set_ylabel('Density')
        axes[0].grid(True, alpha=0.3)
        
        # Q-Q plot for normality check
        from scipy import stats
        stats.probplot(values, dist="norm", plot=axes[1])
        axes[1].set_title(f'Q-Q Plot (Normality Check) - {ammeter_type.upper()}')
        axes[1].grid(True, alpha=0.3)
        
        plt.tight_layout()
