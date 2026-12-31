# Web

The screens, in React. They show the XP and levels they are given and never
decide them.

Set up and start it from the project folder, as the main README describes. To run
only these tests, use `npm test` in this folder.

- `api.js` makes every call to the server. Vite passes `/api` to it on port 8000.
- `Rating.jsx` is the only place that decides how a rating looks. It stays a
  number from 1 to 5 everywhere else.
