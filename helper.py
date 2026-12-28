import pandas as pd


# ----------------------------------
# 1. Country and Year List
# ----------------------------------

def country_year_list(df):

    years = sorted(df['Year'].dropna().unique().tolist())
    years.insert(0, 'Overall')

    countries = sorted(df['region'].dropna().unique().tolist())
    countries.insert(0, 'Overall')

    return years, countries


# ----------------------------------
# 2. Fetch Medal Tally
# ----------------------------------

def fetch_medal_tally(df, year, country):

    medal_df = df[df['Medal'].notna()].copy()

    if year != 'Overall':
        medal_df = medal_df[medal_df['Year'] == year]

    if country != 'Overall':
        medal_df = medal_df[medal_df['region'] == country]

    medal_tally = medal_df.groupby('region').agg(
        Gold=('Medal', lambda x: (x == 'Gold').sum()),
        Silver=('Medal', lambda x: (x == 'Silver').sum()),
        Bronze=('Medal', lambda x: (x == 'Bronze').sum())
    )

    medal_tally['Total'] = (
        medal_tally['Gold'] +
        medal_tally['Silver'] +
        medal_tally['Bronze']
    )

    medal_tally = medal_tally.sort_values(
        ['Gold', 'Silver', 'Bronze'],
        ascending=False
    )

    medal_tally.reset_index(inplace=True)

    return medal_tally


# ----------------------------------
# 3. Data Over Time
# ----------------------------------

def data_over_time(df, col):

    data = df.groupby('Year')[col].nunique().reset_index()

    data.rename(
        columns={
            'Year': 'Edition',
            col: col
        },
        inplace=True
    )

    return data


# ----------------------------------
# 4. Most Successful Athletes
# ----------------------------------

def most_successful(df, sport):

    temp_df = df[df['Medal'].notna()].copy()

    if sport != 'Overall':
        temp_df = temp_df[temp_df['Sport'] == sport]

    x = (
        temp_df.groupby(['Name', 'Sport'])
        .agg(
            Total_Medals=('Medal', 'count')
        )
        .reset_index()
        .sort_values('Total_Medals', ascending=False)
        .head(15)
    )

    return x


# ----------------------------------
# 5. Year-wise Medal Tally
# ----------------------------------

def yearwise_medal_tally(df, country):

    temp_df = df[
        (df['region'] == country) &
        (df['Medal'].notna())
    ]

    final = (
        temp_df.groupby('Year')['Medal']
        .count()
        .reset_index()
    )

    return final


# ----------------------------------
# 6. Country Event Heatmap
# ----------------------------------

def country_event_heatmap(df, country):

    temp_df = df[
        (df['region'] == country) &
        (df['Medal'].notna())
    ]

    pt = pd.crosstab(
        temp_df['Sport'],
        temp_df['Medal']
    )

    return pt


# ----------------------------------
# 7. Most Successful Country Athletes
# ----------------------------------

def most_successful_countrywise(df, country):

    temp_df = df[
        (df['region'] == country) &
        (df['Medal'].notna())
    ]

    x = (
        temp_df.groupby(['Name', 'Sport'])
        .agg(
            Total_Medals=('Medal', 'count')
        )
        .reset_index()
        .sort_values('Total_Medals', ascending=False)
        .head(10)
    )

    return x


# ----------------------------------
# 8. Weight vs Height
# ----------------------------------

def weight_v_height(df, sport):

    athlete_df = df.drop_duplicates(
        subset=['Name', 'region', 'Sport']
    )

    if sport != 'Overall':
        athlete_df = athlete_df[
            athlete_df['Sport'] == sport
        ]

    athlete_df = athlete_df.dropna(
        subset=['Height', 'Weight']
    )

    return athlete_df


# ----------------------------------
# 9. Men vs Women Participation
# ----------------------------------

def men_vs_women(df):

    athlete_df = df.drop_duplicates(
        subset=['Name', 'Sex', 'Year', 'Sport']
    )

    final = pd.crosstab(
        athlete_df['Year'],
        athlete_df['Sex']
    ).reset_index()

    final.rename(
        columns={
            'M': 'Male',
            'F': 'Female'
        },
        inplace=True
    )

    for col in ['Male', 'Female']:
        if col not in final.columns:
            final[col] = 0

    return final