import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")

class EpidemicTestSimulator:

    """Extracts, validates, transforms and visualizes empiric flu data; simulates and visualizes required flu screens."""

    def __init__(self, scaling=0.01):
        self.factor=scaling                                                        # assumption scaling: 1% are severe and local cases and must be geno-typed

        try:
            flu_data = pd.read_csv("flu_data.csv", sep=";")          # based on AGES influenza data, season 2025/2026
            logging.info("Loading and processing seasonal flu data...")
            self.validate_transform(flu_data)

        except:
            logging.error("No data could be found: check for a file 'flu_data.csv' in the current working directory.")



    def validate_transform(self,data):
        """Checks data format and NaNs."""

        if list(data.columns) == ["KW", "Inzidenz"]:
            logging.info("Passed data formatting check.")
        else:
            raise ValueError(f"Columns do not match: {list(data.columns)}")

        print(data.head(3))
        #print(data)
        length = len(data)
        data = data.replace(0, np.nan)                          # zeros indicate no weekly tracking; therefore, no data is available (i.e. holidays)

        if (data["Inzidenz"].isna().sum()) / length <= 0.1:
            self.data = data.ffill()
            logging.info("Dataset approved and completed.")
        else:
            raise ValueError(f"Lacking critical amount of weekly data: {data["Inzidenz"].isna().sum()} weeks")

        self.weekly_cases = np.array(self.data["Inzidenz"])
        print("weekly cases:", self.weekly_cases)
        avg_single_values = self.weekly_cases / 7                           # calculated average daily cases on a week base
        self.avg_daily_cases = np.repeat(avg_single_values, 7)      # average daily cases for each day of the week (Mo-Su)
        #print("daily cases:", self.daily_cases)
        logging.info("Daily case array is now available.")



    def simulate(self):
        """Simulating required daily screens based on a Poisson distribution with lambda = average daily case * scaling factor"""

        self.lambda_per_day = self.factor * self.avg_daily_cases
        self.experiments_per_day = np.random.poisson(self.lambda_per_day)
        print("daily screens:", self.experiments_per_day)
        logging.info("Daily experiment array is now available.")
        return self.experiments_per_day




    def visualize(self,visual_number):
        """Visualization of average daily cases, daily screens and daily lambda; stores charts as .png"""

        fig,ax= plt.subplots(figsize=(10, 6))
        sns.lineplot(y=self.avg_daily_cases, x=np.arange(1,len(self.avg_daily_cases)+1), label="weekly cases", color="r", linestyle="--", ax=ax)
        ax.set_xlabel("day")
        ax.set_ylabel("weekly flu cases")
        ax2 = ax.twinx()
        sns.lineplot(y=self.experiments_per_day, x=np.arange(1,len(self.avg_daily_cases)+1), label="actual screens", marker='.', color="b", ax=ax2)
        sns.lineplot(y=self.lambda_per_day, x=np.arange(1, len(self.avg_daily_cases) + 1), label="lambda", marker='*', color="g", ax=ax2)
        ax2.set_ylabel("actual screens & lambda")
        plt.legend(loc='lower right')
        plt.title(f"flu cases and screens in season {visual_number}", fontweight="bold")
        plt.xlim(0, len(self.avg_daily_cases))
        plt.xticks(np.arange(0, len(self.avg_daily_cases) + 1, 7))
        plt.ylim(0)
        ymin2, ymax2 = ax2.get_ylim()
        ax2.set_yticks(np.arange(0, ymax2 + 1, 1))
        ymin1, ymax1 = ax.get_ylim()
        ax.set_yticks(np.arange(0, ymax1 + 1, 100))
        plt.tight_layout()
        plt.savefig(f"output/season_plot_{visual_number}.png")