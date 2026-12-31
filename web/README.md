# Web

The screens, in React. They show the XP and levels they are given and never
decide them.

Set up and start it from the project folder, as the main README describes. To run
only these tests, use `npm test` in this folder.

- `api.js` makes every call to the server. Vite passes `/api` to it on port 8000.
- `Hero.jsx` is the level, XP bar and character. `QuestLog.jsx` and `QuestCard.jsx`
  are the quests under it. `Shop.jsx` is the shop.
- `SignIn.jsx` creates an account or signs in to one.
- `Intro.jsx` is the username screen and slides for a new player. `Tour.jsx` then
  points at each part of the page. **Guide** in the menu replays both.
- `Badges.jsx` shows badges and the Payday! item. `TimePicker.jsx` is the time field.
- `backgrounds` holds one picture for each background. The main `backgrounds`
  folder draws them.
- `avatars` holds one picture for each character and shirt. The main `avatars`
  folder draws them.
- `Rating.jsx` is the only place that decides how a rating looks. It stays a
  number from 1 to 5 everywhere else.
- `preview` is a page that shows the real screens with sample quests and no server.
  `npm run preview-page` builds it into `dist-preview`.
