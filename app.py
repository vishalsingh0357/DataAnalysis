import streamlit as st
import pandas as pd
import preprocessor, helper
import plotly.express as px
from matplotlib import pyplot as plt
import seaborn as sns
import plotly.figure_factory as ff
import scipy  # FIX: Added this import for create_distplot to resolve ImportError

# Load and preprocess data
df = pd.read_csv('athlete_events.csv')
region_df = pd.read_csv('noc_regions.csv')
df = preprocessor.preprocess(df, region_df)

# Streamlit sidebar setup
st.sidebar.title("Olympics Analysis")
st.sidebar.image('FJSZFERHTHKFF2W.jpg')
user_menu = st.sidebar.radio(
    'Select an Option',
    ('Medal Tally', 'Overall Analysis', 'Country-wise Analysis', 'Athlete wise Analysis')
)

# --- Medal Tally Section ---
if user_menu == 'Medal Tally':
    st.sidebar.header("Medal Tally")
    years, country = helper.country_year_list(df)
    selected_year = st.sidebar.selectbox("Select Years", years)
    selected_country = st.sidebar.selectbox("Select Country", country)

    medal_tally = helper.fetch_medal_tally(df, selected_year, selected_country)
    if selected_year == "Overall" and selected_country == "Overall":
        st.title("Overall Tally")
    if selected_year != 'Overall' and selected_country == 'Overall':
        st.title("Medal Tally in " + str(selected_year) + " Olympics")
    if selected_year == 'Overall' and selected_country != 'Overall':
        st.title(selected_country + " overall performance")
    if selected_year != 'Overall' and selected_country != 'Overall':
        st.title(selected_country + " performance in " + str(selected_year) + " Olympics")
    st.table(medal_tally)

# --- Overall Analysis Section ---
if user_menu == 'Overall Analysis':
    editions = df['Year'].unique().shape[0] - 1
    cities = df['City'].unique().shape[0]
    sports = df['Sport'].unique().shape[0]
    events = df['Event'].unique().shape[0]
    athletes = df['Name'].unique().shape[0]
    nations = df['region'].unique().shape[0]

    st.title("Top Statistics")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.header("Editions")
        st.title(editions)
    with col2:
        st.header("Hosts")
        st.title(cities)
    with col3:
        st.header("Sports")
        st.title(sports)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.header("Events")
        st.title(events)
    with col2:
        st.header("Nations")
        st.title(nations)
    with col3:
        st.header("Athletes")
        st.title(athletes)

    nations_over_time = helper.data_over_time(df, 'region')
    fig = px.line(nations_over_time, x="Edition", y="region")
    st.title("Participation Graph through the years")
    st.plotly_chart(fig)

    events_over_time = helper.data_over_time(df, 'Event')
    fig = px.line(events_over_time, x="Edition", y="Event")
    st.title("Events over the years")
    st.plotly_chart(fig)

    athlete_over_time = helper.data_over_time(df, 'Name')
    fig = px.line(athlete_over_time, x="Edition", y="Name")
    st.title("Athletes over the years")
    st.plotly_chart(fig)

    st.title("No of Events over time (Every sport)")
    fig, ax = plt.subplots(figsize=(20, 20))
    x = df.drop_duplicates(['Year', 'Sport', 'Event'])
    ax = sns.heatmap(
        x.pivot_table(index='Sport', columns='Year', values='Event', aggfunc='count').fillna(0).astype('int'),
        annot=True)
    st.pyplot(fig)

    st.title("Most successful Athletes")
    sport_list = df['Sport'].unique().tolist()
    sport_list.sort()
    sport_list.insert(0, 'Overall')

    selected_sport = st.selectbox('Select a sport', sport_list)
    x = helper.most_successful(df, selected_sport)
    st.table(x)

# --- Country-wise Analysis Section ---
if user_menu == "Country-wise Analysis":
    st.sidebar.title('Country-wise Analysis')

    country_list = df['region'].dropna().unique().tolist()
    country_list.sort()

    selected_country = st.sidebar.selectbox('Select a Country', country_list)

    country_df = helper.yearwise_medal_tally(df, selected_country)
    fig = px.line(country_df, x="Year", y="Medal")
    st.title(selected_country + " Medal Tally over the years")
    st.plotly_chart(fig)

    st.title(selected_country + " Excel in the following sports")
    pt = helper.country_event_heatmap(df, selected_country)

    # --- FIX: Check for empty DataFrame before plotting heatmap to resolve ValueError ---
    if not pt.empty:
        fig, ax = plt.subplots(figsize=(20, 20))
        ax = sns.heatmap(pt, annot=True)
        st.pyplot(fig)
    else:
        st.warning(f"No medal data available for {selected_country} to generate the heatmap.")
    # --- END OF FIX ---

    st.title("Top 10 athletes of " + selected_country)
    top10_df = helper.most_successful_country_wise(df, selected_country)
    st.table(top10_df)

# --- Athlete wise Analysis Section ---
if user_menu == "Athlete wise Analysis":
    # Remove duplicate athletes based on 'Name' and 'region'
    athlete_df = df.drop_duplicates(subset=['Name', 'region'])

    # Drop missing values and extract ages for different medal categories
    overall_age = athlete_df['Age'].dropna()
    gold_age = athlete_df[athlete_df['Medal'] == 'Gold']['Age'].dropna()
    silver_age = athlete_df[athlete_df['Medal'] == 'Silver']['Age'].dropna()
    bronze_age = athlete_df[athlete_df['Medal'] == 'Bronze']['Age'].dropna()

    # Create the distribution plot
    fig = ff.create_distplot(
        [overall_age, gold_age, silver_age, bronze_age],
        ['Overall Age', 'Gold Medalist', 'Silver Medalist', 'Bronze Medalist'],
        show_hist=False, show_rug=False
    )

    fig.update_layout(autosize=False, width=1000, height=600)

    st.title("Distribution of Age")
    st.plotly_chart(fig)

    x = []
    name = []
    famous_sports = ['Basketball', 'Judo', 'Football', 'Tug-Of-War', 'Athletics',
                     'Swimming', 'Badminton', 'Sailing', 'Gymnastics',
                     'Art Competitions', 'Handball', 'Weightlifting', 'Wrestling',
                     'Water Polo', 'Hockey', 'Rowing', 'Fencing',
                     'Shooting', 'Boxing', 'Taekwondo', 'Cycling', 'Diving', 'Canoeing',
                     'Tennis', 'Golf', 'Softball', 'Archery',
                     'Volleyball', 'Synchronized Swimming', 'Table Tennis', 'Baseball',
                     'Rhythmic Gymnastics', 'Rugby Sevens',
                     'Beach Volleyball', 'Triathlon', 'Rugby', 'Polo', 'Ice Hockey']
    for sport in famous_sports:
        temp_df = athlete_df[athlete_df['Sport'] == sport]
        x.append(temp_df[temp_df['Medal'] == 'Gold']['Age'].dropna())
        name.append(sport)

    # Filter out empty lists to prevent errors in create_distplot
    cleaned_x = [age_list for age_list in x if not age_list.empty]
    cleaned_names = [name for age_list, name in zip(x, famous_sports) if not age_list.empty]

    # Check if there's any data to plot before calling create_distplot
    if cleaned_x:
        fig = ff.create_distplot(cleaned_x, cleaned_names, show_hist=False, show_rug=False)
        fig.update_layout(autosize=False, width=1000, height=600)
        st.title("Distribution of Age wrt Sports(Gold Medalist)")
        st.plotly_chart(fig)
    else:
        st.warning("No gold medal data available for the famous sports list.")
