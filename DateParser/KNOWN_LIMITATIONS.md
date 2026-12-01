
# Known Limitations and Edge Cases

## Missing Date Components

- **Missing day creates an invalid date**
  - Example: `02/49` when today is January 31
  - Current behavior: Raises `ValueError` because February 31 is invalid
  - Possible solution: Use the last valid day of the month

- **Missing year creates an invalid date**
  - Example: `02/29` when the current year is 2026
  - Current behavior: Raises `ValueError` because 2026 is not a leap year
  - Possible solution: Use the nearest leap year

## Ambiguous Date Formats

- **Month/day vs. day/month**
  - Example: `05/06`
  - Current behavior: Assumes May 6
  - Possible solution: Allow a preferred date format

- **Month/day vs. month/year**
  - Example: `10/26`
  - Current behavior: Assumes October 26 of the current year
  - Possible solution: Use additional context

- **Two-digit year at the beginning**
  - Example: `26/11/23`
  - Current behavior: Interprets the last number as the year, resulting in November 26, 2023
  - Decision: Keep DD/MM/YY interpretation when MM/DD/YY is invalid
  - Limitation: Cannot distinguish YY/MM/DD from DD/MM/YY without additional context


## Weekday Handling

- **Weekday has already passed**
  - Example: Today is Thursday, input is `Monday`
  - Current behavior: Returns Monday of the current week
  - Possible solution: Return the upcoming Monday instead

- **Relative weekdays**
  - Example: `next Tuesday`, `last Friday`
  - Current behavior: Not recognized
  - Possible solution: Support relative weekday expressions

## Date Formatting

- **Mixed separators**
  - Example: `11/23-2026`
  - Current behavior: Accepted
  - Possible solution: Require consistent separators

