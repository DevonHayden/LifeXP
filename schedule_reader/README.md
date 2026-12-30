# Schedule reader

Takes a screenshot or PDF of a class or work schedule and returns draft
activities. It never saves anything or gives XP. The player checks the draft
first.

Draft format, which the screens can build against using sample data:

```json
{
  "activities": [
    {
      "name": "Calc II",
      "rating": 3,
      "days": ["mon", "wed"],
      "start_time": "10:00",
      "end_time": "11:20",
      "first_date": "2027-01-11",
      "last_date": null
    }
  ]
}
```

- `rating` is 1 to 5. The rules turn it into XP.
- A field the AI couldn't read is `null`, so the player can fill it in.
- A shift that ends after midnight has an `end_time` earlier than its
  `start_time`, and belongs to the day it started.
