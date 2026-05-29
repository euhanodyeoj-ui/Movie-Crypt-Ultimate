# Movie Crypt Ultimate

This package includes three apps in one Streamlit interface:

1. **Movie Crypt 2.0** — poster grid, VHS list, collection stats, search, genre, format, watched status, and sorting filters.
2. **Horror Night Picker** — choose a mood and filter by genre, runtime, rating, and unwatched status, then randomly pick a movie.
3. **Retro Video Store Browser** — browse your collection as creepy shelves organized by genre, decade, or format.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py --server.address 0.0.0.0
```

To use it on your iPhone, keep your computer and iPhone on the same Wi-Fi, then open the Network URL shown by Streamlit on your phone.

## Data

The app reads `movie_library.csv`. To update the collection later, replace that file with a new export using the same column names.
