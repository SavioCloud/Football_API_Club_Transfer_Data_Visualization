
# Global Soccer Transfer Explorer

An interactive data visualization dashboard for exploring soccer player transfers across Europe's Big Five leagues. Built with **D3.js**, the project uses a geographic network map to visualize player movements between clubs, transfer activity over time, and disclosed transfer fees.

---

## Project Overview

Soccer transfers are often presented in tables that make geographic relationships and movement patterns difficult to identify. This project provides an interactive alternative that allows users to explore transfer connections, compare clubs, and investigate individual player transfers through a single dashboard.

### Dataset at a Glance

| Statistic | Value |
|---|---:|
| Selectable Clubs | 96 |
| Mapped Transfer Records | 4,508 |
| European Leagues | 5 |
| Reference Season | 2025–26 |

The application covers Europe's Big Five leagues:

- Premier League
- La Liga
- Serie A
- Bundesliga
- Ligue 1

Additional clubs outside these leagues are included as transfer partners when their geographic coordinates are available.

---

## Features

- **Interactive World Map:** Pan, zoom, and switch between European and global views.
- **Transfer Connections:** Curved lines represent player movements, with arrowheads indicating transfer direction in individual club views.
- **Club Markers:** Circle sizes represent relative transfer activity within the filtered selection. Clicking a Big Five club updates the dashboard.
- **Interactive Filters:** Explore transfers by league, club, calendar year, transfer type, and incoming or outgoing direction.
- **Dynamic Summary Cards:** Display total mapped transfers, paid transfers, loans, and total disclosed fees.
- **Transfer Summary:** Calculate incoming transfers, outgoing transfers, net transfer flow, and net disclosed spending.
- **Player Details:** Click a transfer connection to view the player's name, origin, destination, year, transfer type, and available fee.
- **Transfer History:** Expand the Full Stats section to explore the selected player's recorded transfer history.
- **Reset Filters:** Return to the unrestricted overview and European map view.

---

## Data Collection and Preprocessing

Transfer data was collected using **API-Football** and stored in **MongoDB** before being exported to CSV. Python and pandas were used to prepare the data for visualization.

### Data Pipeline

API-Football → MongoDB → CSV → Python/pandas → Cleaned Datasets → D3.js Dashboard

### Preprocessing Workflow

1. Removed records without origin or destination club names.
2. Standardized selected club names and converted dates into a consistent format.
3. Created a unique club dataset using club IDs.
4. Assigned approximate geographic coordinates to the Big Five clubs and additional transfer partners.
5. Assigned league labels based on the 2025–26 reference rosters.
6. Exported the cleaned transfer and geographic club datasets for use in D3.js.

Exploratory data analysis (EDA) was also performed in Python to investigate transfer patterns before developing the interactive dashboard.

---

## Visualization Design

The geographic map is the main visualization because it makes spatial relationships between clubs easier to explore. Curved quadratic Bézier paths connect origin and destination clubs, while color distinguishes transfer categories.

### Transfer Color Legend

| Transfer Type | Color |
|---|---|
| Paid Transfer | 🔵 Blue |
| Loan | 🟠 Orange |
| Free Transfer | 🟢 Green |
| Loan Return | 🩷 Pink |
| Unknown | ⚪ Gray |

### Visual Encoding

| Visual Element | Representation |
|---|---|
| Geographic Position | Club location |
| Circle Size | Relative transfer activity |
| Curved Connection | Player movement between clubs |
| Connection Color | Transfer category |
| Arrowhead | Transfer direction in individual club views |
| Orange Club Marker | Selected club |
| Line Opacity | Reduced clutter in broad overview modes |

Club markers use a square-root radius scale to approximately represent transfer activity through circle area. Marker sizes are recalculated for the current filtered view.

### Interaction Design

The dashboard follows the **overview, filter, and details-on-demand** approach:

1. **Overview:** Begin with a geographic overview of transfer activity.
2. **Filter:** Narrow the data using league, club, year, and transfer filters.
3. **Details on Demand:** Select an individual transfer to inspect player details and recorded transfer history.

Summary statistics update dynamically alongside the map.

---

## Understanding the Statistics

All dashboard statistics are calculated from the currently filtered, mapped transfer records.

| Metric | Definition |
|---|---|
| Total Transfers | Number of matching mapped transfer records |
| Paid Transfers | Number of records classified as Fee |
| Loans | Number of records classified as Loan, excluding loan returns |
| Total Disclosed Fees | Sum of available transfer fees in euros |
| Incoming Transfers | Transfers entering the selected club or group from outside it |
| Outgoing Transfers | Transfers leaving the selected club or group |
| Net Transfer Flow | Incoming transfers minus outgoing transfers |
| Net Disclosed Spend | Disclosed incoming fees minus disclosed outgoing fees |

### Interpreting Net Spending

- **Positive net spend:** More disclosed transfer fees were paid than received.
- **Negative net spend:** More disclosed transfer fees were received than paid.
- **Undisclosed fees:** Excluded from monetary calculations.

> **Note:** For league-level and All Leagues views, transfers within the selected group are included in the overall transfer count but excluded from incoming/outgoing flow and net spending calculations.

---

## Technologies Used

| Technology | Purpose |
|---|---|
| API-Football | Original soccer transfer data source |
| MongoDB | Storage of collected transfer records |
| Python | Data processing and exploratory analysis |
| pandas | Data cleaning and transformation |
| Jupyter Notebook | Data preparation and analysis environment |
| D3.js (v7) | Interactive geographic visualization and filtering |
| HTML | Dashboard structure |
| CSS | Dashboard styling |
| JavaScript | Dashboard functionality and interactions |
| GeoJSON | World map geographic boundaries |

---

## How to Run Locally

### 1. Download the Repository

Download or clone this project repository to your computer.

### 2. Navigate to the Project Folder

Open a terminal in the folder containing `index.html`.

### 3. Start a Local Web Server

Run the following command using Python 3:

```bash
python3 -m http.server 8000
```

### 4. Open the Dashboard

Navigate to the following URL in your web browser:

[http://localhost:8000](http://localhost:8000)

### 5. Explore the Visualization

- Select a league or club.
- Adjust the available filters.
- Zoom and pan across the map.
- Click transfer connections to explore individual players.
- Expand Full Stats to view recorded transfer histories.

### Requirements

- Python 3
- A modern web browser
- An internet connection to load D3.js and the remote world GeoJSON file

> **Note:** No MongoDB connection, API key, or additional API-Football requests are required to run the dashboard using the provided CSV files. Use a local web server rather than opening the HTML file directly so the browser can load the datasets correctly.

---

## Limitations

- **Data Coverage:** The dashboard uses available transfer records rather than a complete historical record of every soccer transfer.
- **Geographic Coverage:** Only transfers with known coordinates for both clubs appear on the map. Records involving unmapped clubs may still appear in individual player histories.
- **League Membership:** League classifications are based on the 2025–26 reference rosters rather than historical league membership at the time of transfer.
- **Time Filtering:** The year filter represents calendar years, not formal soccer seasons.
- **Missing Transfer Fees:** Undisclosed fees limit the completeness of spending calculations. Disclosed fee totals do not necessarily represent actual total expenditure.
- **Geographic Accuracy:** Club coordinates are approximate, and clubs sharing a location may overlap.
- **Visual Clutter:** Multiple transfers between the same clubs can produce overlapping arcs. Filtering and zooming help reduce this issue.
- **Player Statistics:** Player details focus on transfer history rather than on-field performance statistics such as goals or assists.

---

## References

- [API-Football](https://www.api-football.com/) — Original soccer transfer data source.
- [D3.js](https://d3js.org/) — Interactive data visualization library.
- [D3 Graph Gallery](https://d3-graph-gallery.com/) — Geographic visualization resource.
- [World GeoJSON](https://github.com/holtzy/D3-graph-gallery) — Geographic boundaries loaded by the application.
- [MongoDB](https://www.mongodb.com/) — Database technology.
- [pandas](https://pandas.pydata.org/) — Python data preprocessing library.

---

## Screenshot of Visualization
<img width="2996" height="1638" alt="image" src="https://github.com/user-attachments/assets/40256d1b-bdd3-47b1-b41b-48e2d75e74ed" />

## Our Video!

https://www.youtube.com/watch?v=llkBhkEEMoU


