import os
import random
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TMDB_TOKEN")

API_URL = "https://api.themoviedb.org/3/discover/movie"
POSTER_BASE = "https://image.tmdb.org/t/p/w500"

# ИЗМЕНЕНИЕ: Настройка страницы (должна идти первой командой Streamlit)
st.set_page_config(
    page_title="MovieMatch",
    page_icon="🎬",
    layout="wide"
)

# ИЗМЕНЕНИЕ: Собственная палитра цветов (CSS)
st.markdown("""
<style>
    /* Меняем фон всего приложения на темно-фиолетовый */
    .stApp {
        background-color: #1a0b2e;
        color: #ffffff;
    }
    
    /* Меняем стиль заголовков */
    h1, h2, h3 {
        color: #ff2a75 !important; 
        font-family: 'Courier New', monospace;
    }
    
    /* Стилизуем кнопку "Подобрать фильмы" */
    .stButton>button {
        background-color: #ff2a75;
        color: white;
        border-radius: 10px;
        border: none;
        font-weight: bold;
        padding: 10px 24px;
        transition: 0.3s;
    }
    
    .stButton>button:hover {
        background-color: #ff5c98;
        color: white;
        transform: scale(1.05);
    }
    
    /* Стилизуем боковую панель, если она появится */
    .css-1d391kg {
        background-color: #2a1145;
    }
</style>
""", unsafe_allow_html=True)

st.title("🎬 MovieMatch")
st.write("Выбери настроение — получи фильмы из реального API.")

# Настроения (добавлено новое)
MOODS = {
    "😂 Хочу посмеяться": "35",
    "😱 Хочу страшное": "27|53",
    "❤️ Хочу романтику": "10749",
    "🚀 Хочу приключения": "12|28",
    "🤯 Хочу подумать": "18|9648|878",
    "😌 Что-нибудь лёгкое": "35|10751|16",
    "💥 Хочу экшена!": "28|12" 
}

def get_movies(mood, company, min_rating, year_from, count):
    if not TOKEN:
        raise ValueError("Не найден TMDB_TOKEN в файле .env")

    genres = MOODS[mood]

    if company == "👨‍👩‍👧 С семьёй":
        genres = "10751|16"

    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "accept": "application/json"
    }

    params = {
        "language": "ru-RU",
        "sort_by": "popularity.desc",
        "include_adult": "false",
        "with_genres": genres,
        "vote_average.gte": min_rating,
        "vote_count.gte": 200,
        "primary_release_date.gte": f"{year_from}-01-01"
    }

    response = requests.get(
        API_URL,
        headers=headers,
        params=params,
        timeout=10
    )

    response.raise_for_status()
    data = response.json()

    movies = data.get("results", [])
    random.shuffle(movies)

    return movies[:count], data

mood = st.selectbox(
    "Какое настроение?",
    list(MOODS.keys())
)

company = st.radio(
    "С кем смотрим?",
    [
        "👤 Один / одна",
        "❤️ Вдвоём",
        "👨‍👩‍👧 С семьёй",
        "🎉 С друзьями"
    ],
    horizontal=True
)

min_rating = st.slider(
    "Минимальный рейтинг",
    min_value=5.0,
    max_value=9.0,
    value=7.0,
    step=0.1
)

year_from = st.number_input(
    "Фильмы не старше года",
    min_value=1980,
    max_value=2026,
    value=2010,
    step=1
)

# Слайдер количества фильмов
movies_count = st.slider(
    "Сколько фильмов подобрать?",
    min_value=1,
    max_value=10,
    value=3,
    step=1
)

if st.button("🎬 Подобрать фильмы", type="primary"):
    try:
        movies, raw_data = get_movies(
            mood,
            company,
            min_rating,
            int(year_from),
            movies_count
        )

        if not movies:
            st.warning("Ничего не найдено. Попробуй изменить фильтры.")
        else:
            # Умная сетка: выводит фильмы рядами по 3
            cols = st.columns(3)
            for index, movie in enumerate(movies):
                with cols[index % 3]:
                    poster_path = movie.get("poster_path")

                    if poster_path:
                        st.image(POSTER_BASE + poster_path, use_container_width=True)

                    st.subheader(movie.get("title", "Без названия"))

                    release_date = movie.get("release_date", "дата неизвестна")
                    
                    # Дополнительное поле: количество голосов
                    vote_count = movie.get("vote_count", 0)
                    
                    st.write(
                        f"⭐ {movie.get('vote_average', 0):.1f} "
                        f"· {release_date[:4]} год "
                        f"· 🗳️ {vote_count} голосов"
                    )

                    overview = movie.get("overview")
                    st.write(overview if overview else "Описание отсутствует.")

            with st.expander("🔍 Посмотреть сырой ответ API"):
                st.json(raw_data["results"][:movies_count])

    except requests.exceptions.HTTPError as error:
        status = error.response.status_code
        if status == 401:
            st.error("Ошибка 401. Проверь TMDB_TOKEN.")
        elif status == 429:
            st.error("Ошибка 429. Слишком много запросов. Попробуй позже.")
        else:
            st.error(f"API вернул ошибку: {status}")

    except requests.exceptions.RequestException:
        st.error("Не удалось подключиться к API. Проверь интернет и VPN.")

    except Exception as error:
        st.error(f"Ошибка: {error}")

st.divider()
st.caption("This product uses the TMDB API but is not endorsed or certified by TMDB.")