import pandas as pd


from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics.pairwise import cosine_similarity


def load_places():
    import pandas as pd
    df = pd.read_csv("data/processed/places.csv")
    df.columns = df.columns.str.strip()
    return df

def encode_categories(df):
    encoder = OneHotEncoder(
        sparse_output=False,
        handle_unknown="ignore"
    )
    encoded = encoder.fit_transform(df[['category']])
    return encoded, encoder


def user_interest_vector(interests, encoder):
    valid_interests = [
        i for i in interests if i in encoder.categories_[0]
    ]

    if not valid_interests:
        return None

    vectors = encoder.transform([[i] for i in valid_interests])
    return vectors.mean(axis=0).reshape(1, -1)


def recommend_places(encoded_places, user_vector, df, top_n=None):
    similarity = cosine_similarity(encoded_places, user_vector).flatten()
    
    df = df.copy()
    df['score'] = similarity

    df = df.sort_values(by='score', ascending=False)

    if top_n:
        return df.head(top_n)
    
    return df

def get_recommendations(user_interests, city,days):
    df = load_places()

    # Filter by city
    df = df[df['city'] == city]
    # 🔥 Filter by user interests
    filtered_df = df[df['category'].isin(user_interests)]

    # If no matching category → return empty (STRICT MODE)
    if filtered_df.empty:
        return filtered_df

# Otherwise use filtered data
    df = filtered_df

    encoded, encoder = encode_categories(df)
    user_vector = user_interest_vector(user_interests, encoder)
    if user_vector is None:
        return df.head(3)

    recommendations = recommend_places(encoded, user_vector, df, top_n=days*2)

    return recommendations



if __name__ == "__main__":
    df = load_places()
    encoded, encoder = encode_categories(df)

    user_interests = ['Beach', 'Nature']
    user_vector = user_interest_vector(user_interests, encoder)

    recommendations = recommend_places(encoded, user_vector, df)

    print("Recommended Places:")
    print(recommendations[['place_name', 'category', 'rating', 'score']])

def generate_itinerary(recommendations, days):
    places = recommendations['place_name'].tolist()

    itinerary = {}
    index = 0

    for day in range(1, days + 1):
        day_plan = []

        if index < len(places):
            day_plan.append({
                "time": "🕘 9:00 AM",
                "place": places[index]
            })
            index += 1

        # Lunch (static)
        day_plan.append({
            "time": "🕛 1:00 PM",
            "place": "Lunch / Explore Local Food"
        })

        if index < len(places):
            day_plan.append({
                "time": "🕓 4:00 PM",
                "place": places[index]
            })
            index += 1

        itinerary[f"Day {day}"] = day_plan

    return itinerary
