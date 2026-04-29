from flask import Flask, render_template, request
import pickle
import pandas as pd
import requests

app = Flask(__name__)

# Load data
movies_list = pickle.load(open("movies_dict.pkl", 'rb'))
movies = pd.DataFrame(movies_list)
similarity = pickle.load(open("sim.pkl", 'rb'))

API_KEY = "8265bd1679663a7ea12ac168da84d2e8"

def fetch_poster(movie_id):
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}&language=en-US"
        response = requests.get(url, timeout=10)
        data = response.json()

        if 'poster_path' in data and data['poster_path'] is not None:
            return "https://image.tmdb.org/t/p/w500/" + data['poster_path']
        else:
            return "https://via.placeholder.com/500x750?text=No+Image"

    except Exception as e:
        print("API Error:", e)
        return "https://via.placeholder.com/500x750?text=No+Image"

def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]

    movies_l = sorted(list(enumerate(distances)),
                      reverse=True,
                      key=lambda x: x[1])[1:6]

    rec = []
    rec_posters = []

    for i in movies_l:
        movie_id = movies.iloc[i[0]].movie_id
        rec.append(movies.iloc[i[0]].title)
        rec_posters.append(fetch_poster(movie_id))

    return rec, rec_posters



@app.route('/')
def home():
    return render_template("index.html",
                           movie_list=movies['title'].values)


@app.route('/recommend', methods=['POST'])
def recommend_movies():
    selected_movie = request.form.get('movie')
    names, posters = recommend(selected_movie)

    return render_template("index.html",
                           movie_list=movies['title'].values,
                           names=names,
                           posters=posters)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)  