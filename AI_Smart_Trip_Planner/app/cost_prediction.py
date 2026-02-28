from sklearn.linear_model import LinearRegression

import pandas as pd



def load_cost_data():
    import pandas as pd
    df = pd.read_csv("data/processed/cost_data.csv")
    df.columns = df.columns.str.strip()
    return df

def prepare_features(df):
    df['daily_cost'] = (
        df['hotel_cost'] +
        df['food_cost'] +
        df['transport_cost'] +
        df['attraction_cost']
    )
    return df


def train_cost_model(df):
    X = df[['daily_cost']]
    y = df['daily_cost']

    model = LinearRegression()
    model.fit(X, y)

    return model

def predict_trip_cost(model, daily_cost, days):
    return int(model.predict([[daily_cost]])[0] * days)


if __name__ == "__main__":
    df = load_cost_data()
    df = prepare_features(df)

    model = train_cost_model(df)

    city = 'Pune'
    days = 3

    daily_cost = df[df['city'] == city]['daily_cost'].values[0]
    total_cost = predict_trip_cost(model, daily_cost, days)

    print(f"Estimated trip cost for {city} ({days} days): ₹{total_cost}")
