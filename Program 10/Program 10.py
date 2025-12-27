"""
placement_viz.py

Place this script in the same folder as:
  Placement_data_full_class.csv

Then run:
  python placement_viz.py

The script will:
 - auto-detect useful columns (salary, placement status, branch, numeric features)
 - create and save plots to the current directory:
     histogram.png, bar_chart_placement.png, facet_grid.png,
     pairplot.png, area_chart.png, pie_placement.png
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import sys

FILE_NAME = 'Placement_data_full_class.csv'  # <-- only filename, no full path

def find_column_by_candidates(cols, candidates):
    cols_l = [c.lower() for c in cols]
    for cand in candidates:
        if cand.lower() in cols_l:
            return cols[cols_l.index(cand.lower())]
    # partial match
    for cand in candidates:
        for i, c in enumerate(cols_l):
            if cand.lower() in c:
                return cols[i]
    return None

def main():
    if not os.path.exists(FILE_NAME):
        print(f"File not found in current directory: {FILE_NAME}")
        sys.exit(1)

    df = pd.read_csv(FILE_NAME)
    cols = df.columns.tolist()
    print("Columns detected:", cols)

    # Heuristic column detection
    placement_col = find_column_by_candidates(cols, ['Placed', 'PlacementStatus', 'Status', 'placement', 'hire_status', 'result'])
    salary_col = find_column_by_candidates(cols, ['Salary', 'CTC', 'Package', 'salary', 'ctc', 'package'])
    branch_col = find_column_by_candidates(cols, ['Branch', 'Dept', 'Department', 'Specialization', 'stream', 'branch'])
    year_col = find_column_by_candidates(cols, ['Year', 'Batch', 'YearOfPassing', 'PassingYear', 'batch', 'year'])
    gender_col = find_column_by_candidates(cols, ['Gender', 'Sex', 'gender'])
    # Numeric columns for pairplot/histogram if salary not found
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()

    # 1) Histogram (bins=10) for salary or first numeric column
    hist_col = salary_col if salary_col is not None else (numeric_cols[0] if numeric_cols else None)
    if hist_col is not None:
        plt.figure(figsize=(8,5))
        sns.histplot(df[hist_col].dropna(), bins=10, kde=False)
        plt.title(f'Histogram ({hist_col}) — bins=10')
        plt.xlabel(hist_col)
        plt.ylabel('Count')
        plt.tight_layout()
        plt.savefig('histogram.png')
        plt.close()
        print("Saved histogram.png")
    else:
        print("No numeric column found for histogram.")

    # 2) Bar Chart for placement status (counts)
    if placement_col is not None:
        plt.figure(figsize=(7,5))
        order = df[placement_col].value_counts().index
        sns.countplot(data=df, x=placement_col, order=order)
        plt.title('Placement status counts')
        plt.xlabel(placement_col)
        plt.ylabel('Count')
        plt.xticks(rotation=30)
        plt.tight_layout()
        plt.savefig('bar_chart_placement.png')
        plt.close()
        print("Saved bar_chart_placement.png")
    else:
        # fallback: try a categorical column (branch or gender)
        fallback_cat = branch_col or gender_col
        if fallback_cat:
            plt.figure(figsize=(8,5))
            order = df[fallback_cat].value_counts().index
            sns.countplot(data=df, x=fallback_cat, order=order)
            plt.title(f'Counts by {fallback_cat}')
            plt.xlabel(fallback_cat)
            plt.ylabel('Count')
            plt.xticks(rotation=30)
            plt.tight_layout()
            plt.savefig('bar_chart_fallback.png')
            plt.close()
            print("Saved bar_chart_fallback.png")
        else:
            print("No categorical column found for bar chart.")

    # 3) Facet plot and Pair plot
    # FacetGrid: numeric (salary or other) across branch (cols) and placement (row) if present
    facet_saved = False
    if hist_col is not None and (branch_col is not None or placement_col is not None):
        # choose row/col for the facet grid
        row = placement_col if placement_col is not None else None
        col = branch_col if branch_col is not None else None
        try:
            g = sns.FacetGrid(df, row=row, col=col, height=3.5, margin_titles=True)
            g.map(sns.histplot, hist_col, bins=8)
            plt.subplots_adjust(top=0.9)
            g.fig.suptitle(f'FacetGrid of {hist_col} by {row or ""} {col or ""}')
            g.fig.savefig('facet_grid.png', bbox_inches='tight')
            plt.close(g.fig)
            print("Saved facet_grid.png")
            facet_saved = True
        except Exception as e:
            print("Could not create facet grid:", e)

    if not facet_saved:
        print("Facet grid not created (missing required columns).")

    # Pair plot for numeric columns (up to 6 columns)
    # Choose numeric columns: salary + top numeric features or all numeric up to 6
    pair_candidates = numeric_cols.copy()
    if hist_col and hist_col not in pair_candidates:
        pair_candidates.insert(0, hist_col)
    pair_candidates = [c for c in pair_candidates if c in df.columns]
    if len(pair_candidates) > 6:
        pair_candidates = pair_candidates[:6]

    if len(pair_candidates) >= 2:
        try:
            pp = sns.pairplot(df[pair_candidates].dropna(), diag_kind='kde', plot_kws={'s': 20})
            pp.fig.suptitle('Pair plot — numeric features', y=1.02)
            pp.savefig('pairplot.png', bbox_inches='tight')
            plt.close(pp.fig)
            print("Saved pairplot.png")
        except Exception as e:
            print("Could not create pairplot:", e)
    else:
        print("Not enough numeric columns for pairplot (need >=2).")

    # 4) Area chart and Pie chart
    # Pie chart: distribution of placement status (or fallback categorical)
    if placement_col is not None:
        counts = df[placement_col].value_counts()
        plt.figure(figsize=(6,6))
        counts.plot.pie(autopct='%1.1f%%', ylabel='')
        plt.title('Placement distribution')
        plt.tight_layout()
        plt.savefig('pie_placement.png')
        plt.close()
        print("Saved pie_placement.png")
    else:
        print("Skipping pie chart (no placement column).")

    # Area chart: stacked counts across branch over index or over year if available
    if branch_col is not None:
        # Build a table: counts per branch per year if year available, else counts per branch across index
        if year_col is not None and year_col in df.columns:
            try:
                pivot = df.pivot_table(index=year_col, columns=branch_col, values=hist_col or placement_col, aggfunc='count', fill_value=0)
                pivot = pivot.sort_index()
                pivot.plot.area(figsize=(10,5), stacked=True)
                plt.title(f'Stacked area: counts by {branch_col} over {year_col}')
                plt.xlabel(year_col)
                plt.ylabel('Count')
                plt.tight_layout()
                plt.savefig('area_chart.png')
                plt.close()
                print("Saved area_chart.png")
            except Exception as e:
                print("Could not create area chart by year:", e)
        else:
            # fallback: cumulative counts across index (ordered by appearance)
            try:
                counts = df.groupby(branch_col).size().sort_values(ascending=False)
                # convert to cumulative proportion to show as area-like chart
                cum = counts.cumsum()
                fig, ax = plt.subplots(figsize=(8,5))
                ax.fill_between(range(len(cum)), cum.values, step='mid', alpha=0.6)
                ax.set_xticks(range(len(cum)))
                ax.set_xticklabels(cum.index, rotation=30)
                ax.set_ylabel('Cumulative count')
                ax.set_title(f'Area-like cumulative counts by {branch_col}')
                plt.tight_layout()
                fig.savefig('area_chart.png')
                plt.close(fig)
                print("Saved area_chart.png (fallback)")
            except Exception as e:
                print("Could not create fallback area chart:", e)
    else:
        print("Skipping stacked area chart (no branch/department column).")

    print("\nAll done. Check generated PNG files in current directory.")

if __name__ == '__main__':
    main()
