
import streamlit as st
import pandas as pd
import movies as mv

# ---------------- SESSION STATE ----------------

if "watchlist" not in st.session_state:
    st.session_state.watchlist = []

if "playing" not in st.session_state:
    st.session_state.playing = None

if "search_results" not in st.session_state:
    st.session_state.search_results = []

# Store user ratings
if "user_ratings" not in st.session_state:
    st.session_state.user_ratings = {}


# ---------------- FUNCTIONS ----------------

def add_to_watchlist(name):

    if name not in st.session_state.watchlist:

        st.session_state.watchlist.append(name)

        st.toast(name + " added to Watchlist!")


def play_trailer(trailer):

    st.session_state.playing = trailer


def stop_trailer():

    st.session_state.playing = None


# Function to save movie rating
def save_rating(name, rating):
    st.session_state.user_ratings[name] = rating
    st.toast("Your rating has been saved!")


# Function to display stars
def display_rating(rating):

    rate = int(rating // 2)

    return "⭐" * rate


# ---------------- MOVIE CARD ----------------

def show_card(name, movie, prefix):

    key = name + "_" + prefix

    with st.container(border=True):

        st.subheader("🎬 " + name)

        st.write(movie["about"])

        st.write(
            f"Language: {movie['language']} | "
            f"Year: {movie['year']} | "
            f"Genre: {movie['genre']}"
        )

        st.caption(
            "Rating: " + display_rating(movie["rating"])
        )

        c1, c2 = st.columns(2)

        c1.button(
            "▶ Play Trailer",
            key=f"play_{key}",
            on_click=play_trailer,
            args=(key,),
            use_container_width=True
        )

        c2.button(
            "➕ Add to Watchlist",
            key=f"add_{key}",
            on_click=add_to_watchlist,
            args=(name,),
            use_container_width=True
        )

        # ---------------- RATE THIS MOVIE ----------------
        
        # ---------------- MOVIE DETAILS ----------------

        with st.expander("🎬 View Details & Rate Movie"):
            st.write("⭐ Rate This Movie")
            user_rating = st.slider(
                        "Give your rating out of 10",
                        min_value=1,
                        max_value=10,
                        value=st.session_state.user_ratings.get(name, 5),
                        key="rating_" + key
                    )
            st.button(
                        "Save My Rating",
                        key="save_rating_" + key,
                        on_click=save_rating,
                        args=(name, user_rating)
                    )
            
                    # Display saved rating
            if name in st.session_state.user_ratings:
            
                st.success(
                            "Your Rating: "
                            + str(st.session_state.user_ratings[name])
                            + "/10"
                        )
            

            st.write("**Movie Name:**", name)

            st.write(
                "**Director:**",
                movie.get("director", "Not available")
            )

            st.write(
                "**Actors:**",
                movie.get("actors", "Not available")
            )

            st.write(
                "**Duration:**",
                movie.get("duration", "Not available")
            )

            st.write(
                "**Release Date:**",
                movie.get("release_date", "Not available")
            )

            st.write(
                "**Description:**",
                movie["about"]
            )

    # ---------------- PLAY TRAILER ----------------

    if st.session_state.playing == key:

        if movie.get("trailer"):

            st.video(movie["trailer"])

        else:

            st.info("Trailer is not available.")

        st.button(
            "Close Trailer",
            key="stop_" + key,
            on_click=stop_trailer
        )


# ---------------- SIDEBAR ----------------

st.sidebar.header("🎬 Movie Search Bar")

selected_name = st.sidebar.text_input("Enter your name")

selected_age = st.sidebar.slider(
    "Select your age",
    min_value=5,
    max_value=80,
    value=15
)

st.sidebar.header("🔎 Filters")

selected_language = st.sidebar.selectbox(
    "Languages",
    ["All", "English", "Hindi", "Telugu", "Marathi"]
)


# Get available genres

all_genres = []

for name, info in mv.movie_list.items():

    if info["genre"] not in all_genres:

        all_genres.append(info["genre"])


selected_genres = st.sidebar.multiselect(
    "Select Genre",
    all_genres
)


selected_rating = st.sidebar.slider(
    "Minimum Rating",
    min_value=1,
    max_value=10,
    value=1
)


# ---------------- TITLE ----------------

st.title("🎬 Movie Recommendation App")

st.write(
    "Welcome " + selected_name + "! "
    if selected_name else "Discover your favourite movies!"
)


tab1, tab2, tab3, tab4 = st.tabs(
    [
        "⭐ Recommended",
        "📋 All Movies",
        "🍿 My Watchlist",
        "🔍 Search"
    ]
)


# ---------------- TAB 1: RECOMMENDED ----------------

with tab1:

    st.header("⭐ Recommended Movies")

    found = False

    for title, info in mv.movie_list.items():

        age_ok = selected_age >= info["min_age"]

        lang_ok = (
            selected_language == "All"
            or selected_language == info["language"]
        )

        genre_ok = (
            len(selected_genres) == 0
            or info["genre"] in selected_genres
        )

        rating_ok = info["rating"] >= selected_rating

        if age_ok and lang_ok and genre_ok and rating_ok:

            found = True

            show_card(title, info, "recommended")

    if not found:

        st.warning("No movies found matching your filters.")


# ---------------- TAB 2: ALL MOVIES ----------------

with tab2:

    st.header("📋 All Movies")

    for name, details in mv.movie_list.items():

        show_card(name, details, "all")


# ---------------- TAB 3: WATCHLIST ----------------

with tab3:

    st.header("🍿 My Watchlist")

    if len(st.session_state.watchlist) == 0:

        st.info("Your watchlist is empty.")

    else:

        for name in st.session_state.watchlist:

            if name in mv.movie_list:

                show_card(
                    name,
                    mv.movie_list[name],
                    "watchlist"
                )


# ---------------- TAB 4: SEARCH BY KEYWORD ----------------

with tab4:

    st.header("🔍 Search Movies")

    search_movie = st.text_input(
        "Enter movie name or keyword",
        placeholder="Example: Avengers, superhero, comedy..."
    )

    if search_movie:

        found = False

        for name, details in mv.movie_list.items():

            movie_name = name.lower()

            movie_about = details["about"].lower()

            keyword = search_movie.lower()

            # Search in movie name or description

            if keyword in movie_name or keyword in movie_about:

                found = True

                show_card(name, details, "search")

        if not found:

            st.warning("No movies found. Try another keyword!")

    else:

        st.info("Enter a movie name or keyword to search.")
