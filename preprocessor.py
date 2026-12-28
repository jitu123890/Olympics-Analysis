import pandas as pd


def preprocess(df, region_df):

    # Make copies of original datasets
    df = df.copy()
    region_df = region_df.copy()

    # Remove duplicate records
    df.drop_duplicates(inplace=True)

    # Remove duplicate NOC entries
    region_df.drop_duplicates(subset=['NOC'], inplace=True)

    # Merge country information
    df = df.merge(
        region_df[['NOC', 'region']],
        on='NOC',
        how='left'
    )

    # Remove 1906 Intercalated Games
    df = df[df['Year'] != 1906]

    # Remove rows without country information
    # Keep missing values in other columns for analysis
    df.reset_index(drop=True, inplace=True)

    return df