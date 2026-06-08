"""
Graph Generation Module for Heart Rate and Frequency Visualization
Creates and saves graphs for heart rate and frequency data.
"""

import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import numpy as np
from typing import List


class GraphGenerator:
    """Generates graphs for heart rate and frequency visualization."""
    
    def __init__(self, figsize=(10, 6)):
        """
        Initialize the graph generator.
        
        Args:
            figsize (tuple): Figure size (width, height)
        """
        self.figsize = figsize
    
    def generate_bpm_graph(self, time_axis: List[float], bpm_values: List[float], 
                          filepath: str) -> bool:
        """
        Generate and save a BPM vs Time graph.
        
        Args:
            time_axis (list): Time values in seconds
            bpm_values (list): BPM values
            filepath (str): Path to save the graph
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            plt.figure(figsize=self.figsize)
            
            # Convert to numpy arrays for easier manipulation
            time_axis = np.array(time_axis)
            bpm_values = np.array(bpm_values)
            
            # Create the plot
            plt.plot(time_axis, bpm_values, linewidth=2, color='#FF6B6B', marker='o', markersize=3)
            
            # Styling
            plt.title('Heart Rate (BPM) vs Time', fontsize=16, fontweight='bold')
            plt.xlabel('Time (seconds)', fontsize=12)
            plt.ylabel('Heart Rate (BPM)', fontsize=12)
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            
            # Add average line
            if len(bpm_values) > 0:
                avg_bpm = np.mean(bpm_values)
                plt.axhline(y=avg_bpm, color='blue', linestyle='--', linewidth=1.5, 
                           label=f'Average: {avg_bpm:.1f} BPM', alpha=0.7)
                plt.legend()
            
            # Save the figure
            plt.savefig(filepath, dpi=100, bbox_inches='tight')
            plt.close()
            
            return True
        except Exception as e:
            print(f"Error generating BPM graph: {e}")
            return False
    
    def generate_frequency_graph(self, time_axis: List[float], frequency_values: List[float], 
                                filepath: str) -> bool:
        """
        Generate and save a Frequency vs Time graph.
        
        Args:
            time_axis (list): Time values in seconds
            frequency_values (list): Frequency values in Hz
            filepath (str): Path to save the graph
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            plt.figure(figsize=self.figsize)
            
            # Convert to numpy arrays for easier manipulation
            time_axis = np.array(time_axis)
            frequency_values = np.array(frequency_values)
            
            # Create the plot
            plt.plot(time_axis, frequency_values, linewidth=2, color='#4ECDC4', marker='s', markersize=3)
            
            # Styling
            plt.title('Frequency vs Time', fontsize=16, fontweight='bold')
            plt.xlabel('Time (seconds)', fontsize=12)
            plt.ylabel('Frequency (Hz)', fontsize=12)
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            
            # Add average line
            if len(frequency_values) > 0:
                avg_frequency = np.mean(frequency_values)
                plt.axhline(y=avg_frequency, color='red', linestyle='--', linewidth=1.5, 
                           label=f'Average: {avg_frequency:.2f} Hz', alpha=0.7)
                plt.legend()
            
            # Save the figure
            plt.savefig(filepath, dpi=100, bbox_inches='tight')
            plt.close()
            
            return True
        except Exception as e:
            print(f"Error generating Frequency graph: {e}")
            return False
    
    def generate_combined_graph(self, time_axis: List[float], bpm_values: List[float],
                               frequency_values: List[float], filepath: str) -> bool:
        """
        Generate and save a combined graph with both BPM and Frequency.
        
        Args:
            time_axis (list): Time values in seconds
            bpm_values (list): BPM values
            frequency_values (list): Frequency values in Hz
            filepath (str): Path to save the graph
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=self.figsize)
            
            # Convert to numpy arrays
            time_axis = np.array(time_axis)
            bpm_values = np.array(bpm_values)
            frequency_values = np.array(frequency_values)
            
            # BPM plot
            ax1.plot(time_axis, bpm_values, linewidth=2, color='#FF6B6B', marker='o', markersize=3)
            ax1.set_title('Heart Rate (BPM) vs Time', fontsize=14, fontweight='bold')
            ax1.set_ylabel('Heart Rate (BPM)', fontsize=11)
            ax1.grid(True, alpha=0.3)
            
            if len(bpm_values) > 0:
                avg_bpm = np.mean(bpm_values)
                ax1.axhline(y=avg_bpm, color='blue', linestyle='--', linewidth=1.5, 
                           label=f'Average: {avg_bpm:.1f} BPM', alpha=0.7)
                ax1.legend()
            
            # Frequency plot
            ax2.plot(time_axis, frequency_values, linewidth=2, color='#4ECDC4', marker='s', markersize=3)
            ax2.set_title('Frequency vs Time', fontsize=14, fontweight='bold')
            ax2.set_xlabel('Time (seconds)', fontsize=11)
            ax2.set_ylabel('Frequency (Hz)', fontsize=11)
            ax2.grid(True, alpha=0.3)
            
            if len(frequency_values) > 0:
                avg_frequency = np.mean(frequency_values)
                ax2.axhline(y=avg_frequency, color='red', linestyle='--', linewidth=1.5, 
                           label=f'Average: {avg_frequency:.2f} Hz', alpha=0.7)
                ax2.legend()
            
            plt.tight_layout()
            plt.savefig(filepath, dpi=100, bbox_inches='tight')
            plt.close()
            
            return True
        except Exception as e:
            print(f"Error generating combined graph: {e}")
            return False
