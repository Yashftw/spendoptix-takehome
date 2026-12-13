# SpendOptix take-home - Yashraj Yadav

Write-up: `SpendOptix_TakeHome_Yashraj_Yadav.pdf` (2 pages)

Files:
- `inventory_raw.csv` - the sample rows as given
- `cleaned_inventory.csv` - same rows + publisher name, cleaned environment, flags, action, notes
- `cleanup.py` - makes the cleaned file from the raw one
- `adstxt_count.py` - counts DIRECT/RESELLER lines in a saved ads.txt file
- `ndtv_ads.txt`, `bhaskar_ads.txt`, `way2news_app-ads.txt` - the files I checked for Task 2 (saved Dec 2026)

To run (just Python 3, nothing to install):

    python cleanup.py
    python adstxt_count.py ndtv_ads.txt

Assumptions:
- a floor of exactly ₹60 is treated as a placeholder, not a real price
- language fixes are marked "(to verify)"
- I didn't make up any reach or CPM numbers, doubtful ones are just flagged
- reach isn't added across rows of the same publisher
