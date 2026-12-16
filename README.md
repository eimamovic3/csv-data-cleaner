# CSV Data Cleaner

Turn a messy CSV export into a clean, consistent file in one command, with a report of every problem that needs a human look.

**The problem:** customer lists, contact exports and order files collected from forms, shops and old systems are full of mistakes: duplicates, extra spaces, `aMRA` and `Amra`, dates written five different ways, phone numbers with and without country codes. Importing them into a CRM, newsletter tool or accounting system fails, or worse, works with bad data.

**The solution:** `clean_csv.py` reads the file (it detects the delimiter and encoding by itself) and:

- normalises column names (`  First Name ` → `first_name`)
- trims spaces and fixes capitalisation of names and cities
- converts all dates to one format (`03.11.2026`, `11/15/2026`, `Nov 20 2026` → `2026-11-03`...)
- lower-cases e-mails and flags invalid ones
- normalises phone numbers to international format (`061 234-567`, `00387 61 234 567` → `+38761234567`)
- removes empty rows and duplicates, including the same e-mail written in different case

It saves a clean **CSV** and an **Excel** file with three sheets: *Clean Data*, *Problems* (row, column, value and what is wrong) and *Summary*.

## Example

Input `sample_data/customers_messy.csv`:

```
  First Name ;Last Name;E-mail;Phone;City;Signup Date
amra;hodzic;Amra.Hodzic@gmail.com;061 234-567;sarajevo;03.11.2026
  Amra ;Hodžić;amra.hodzic@GMAIL.com ;+387 61 234 567;Sarajevo;2026-11-03
TARIK;begic;tarik.begic@outlook.com;00387 62 111 222; MOSTAR ;11/15/2026
...
```

Output `customers_clean.csv`:

```
first_name,last_name,e_mail,phone,city,signup_date
Amra,Hodzic,amra.hodzic@gmail.com,+38761234567,Sarajevo,2026-11-03
Tarik,Begic,tarik.begic@outlook.com,+38762111222,Mostar,2026-11-15
...
```

```
Summary
  rows_in              11
  empty_rows_removed   1
  duplicates_removed   3
  rows_out             7
  problems_flagged     3
```

The *Problems* sheet lists what could not be fixed automatically, for example an e-mail without a domain ending or a date written as "not sure", so nothing is silently lost.

## How to run

```bash
pip install -r requirements.txt
python make_sample_data.py                     # optional: create the demo file
python clean_csv.py sample_data/customers_messy.csv customers_clean
```

The default country code for phone numbers is `+387`; change `DEFAULT_COUNTRY_CODE` at the top of the script for other countries.

## Built with

Python, pandas, openpyxl

**Have a messy file of your own?** Custom rules (specific columns, validation, merging several files, scheduled runs) are easy to add.
