from flask import Flask, render_template, request
import pickle
import pandas as pd


app = Flask(__name__)

# ================= TMDB CONFIG =================
TMDB_BEARER_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiI4NTUyY2VmOWRhMWU0MDRlZGZmMmU1ZWU5NTNlMjFkMiIsIm5iZiI6MTc2ODYyNDM2MC4zMjYwMDAyLCJzdWIiOiI2OTZiMTBlOGNiMTk1Yzk4NTZmMTE1ODAiLCJzY29wZXMiOlsiYXBpX3JlYWQiXSwidmVyc2lvbiI6MX0.aQiX_bMOXynbiz4jK_G070U6OQXu1OQjyxDFBFPYB0M"

HEADERS = {
    "Authorization": f"Bearer {TMDB_BEARER_TOKEN}",
    "accept": "application/json"
}

PLACEHOLDER_POSTER = "https://via.placeholder.com/300x450?text=No+Poster"

# ================= FETCH POSTER =================
def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}"
    try:
        response = requests.get(url, headers=HEADERS, timeout=5)
        response.raise_for_status()
        data = response.json()
        poster_path = data.get("poster_path")
        if poster_path:
            return "https://image.tmdb.org/t/p/w500" + poster_path
        return PLACEHOLDER_POSTER
    except:
        return PLACEHOLDER_POSTER

# ================= LOAD DATA =================
movies_dict = pickle.load(open("movie_dict1.pkl", "rb"))
movies = pd.DataFrame(movies_dict)
similarity = pickle.load(open("similarity1.pkl", "rb"))

# ================= RECOMMEND FUNCTION =================
def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]

    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommendations = []

    for i in movies_list:
        movie_id = movies.iloc[i[0]].movie_id
        recommendations.append({
            "title": movies.iloc[i[0]].title,
            "poster": fetch_poster(movie_id)
        })

    return recommendations

# ================= ROUTES =================
@app.route("/", methods=["GET", "POST"])
def index():
    selected_movie = None
    recommendations = []

    if request.method == "POST":
        selected_movie = request.form.get("movie")
        recommendations = recommend(selected_movie)

    return render_template(
        "index.html",
        movies=movies['title'].values,
        selected_movie=selected_movie,
        recommendations=recommendations
    )

if __name__ == "__main__":
    app.run(debug=True)
