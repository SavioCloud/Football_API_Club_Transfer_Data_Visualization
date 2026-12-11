**Global Soccer Transfer Explorer**

An interactive data visualization dashboard for exploring soccer player transfers across Europe's Big Five leagues. The project uses a geographic network map built with D3.js to show how players move between clubs, how transfer activity varies over time, and how disclosed transfer fees differ across clubs and leagues.

**Project Overview**

Soccer transfers are often presented in tables that make geographic relationships and movement patterns difficult to identify. This project provides an interactive alternative that allows users to explore transfer connections, compare clubs, and investigate individual player transfers through a single dashboard.

The application supports 96 selectable clubs from the 2025–26 rosters of the Premier League, La Liga, Serie A, Bundesliga, and Ligue 1. The unrestricted dashboard displays 4,508 mapped transfer records from the available dataset. Additional clubs outside these leagues are included as transfer partners when their geographic coordinates are available.
Features
- Interactive world map: Pan, zoom, and switch between European and global views.
- Transfer connections: Curved lines represent player movements, with arrowheads indicating transfer direction in individual club views.
- Club markers: Circle sizes represent relative transfer activity within the filtered selection. Clicking a Big Five club updates the dashboard.
- Interactive filters: Explore transfers by league, club, calendar year, transfer type, and incoming or outgoing direction.
- Dynamic summary cards: Display total mapped transfers, paid transfers, loans, and total disclosed fees.
- Transfer summary: Calculate incoming transfers, outgoing transfers, net transfer flow, and net disclosed spending.
- Player details: Click a transfer connection to view the player's name, origin, destination, year, transfer type, and available fee.
- Transfer history: Expand the Full Stats section to explore the selected player's recorded transfer history.
- Reset filters: Return to the unrestricted overview and European map view.
Data Collection and Preprocessing
Transfer data was collected using API-Football and stored in MongoDB before being exported to CSV. Python and pandas were used to prepare the data for visualization.

The preprocessing workflow included:
1. Removing records without origin or destination club names.
2. Standardizing selected club names and converting dates into a consistent format.
3. Creating a unique club dataset using club IDs.
4. Assigning approximate geographic coordinates to the Big Five clubs and additional transfer partners.
5. Assigning league labels based on the 2025–26 reference rosters.
6. Exporting the cleaned transfer and geographic club datasets for use in D3.js.
Exploratory data analysis was also performed in Python to investigate transfer patterns before developing the interactive dashboard.
Visualization Design
The geographic map is the main visualization because it makes the spatial relationships between clubs easier to explore. Curved quadratic Bézier paths connect origin and destination clubs, while color distinguishes transfer categories.
Transfer type	Color
Paid transfer	Blue
Loan	Orange
Free transfer	Green
Loan return	Pink
Unknown	Gray


Club markers use a square-root radius scale to approximately represent transfer activity through circle area. Marker sizes are recalculated for the current filtered view. Selected clubs are highlighted in orange, and transfer lines become more transparent in broad overview modes to reduce clutter.

The dashboard follows an overview, filter, and details-on-demand approach: users can begin with a geographic overview, narrow the data using filters, and then select an individual transfer to inspect player details. Summary statistics update alongside the map.
Understanding the Statistics
All dashboard statistics are calculated from the currently filtered, mapped transfer records.
Metric	Definition
Total transfers	Number of matching mapped transfer records
Paid transfers	Number of records classified as Fee
Loans	Number of records classified as Loan, excluding loan returns
Total disclosed fees	Sum of available transfer fees in euros
Incoming transfers	Transfers entering the selected club or group from outside it
Outgoing transfers	Transfers leaving the selected club or group
Net transfer flow	Incoming transfers minus outgoing transfers
Net disclosed spend	Disclosed incoming fees minus disclosed outgoing fees


For league-level and All Leagues views, transfers within the selected group are included in the overall transfer count but excluded from incoming/outgoing flow and net spending calculations. A positive net spend indicates more disclosed fees paid than received; a negative value indicates more received than paid. Undisclosed fees are not included in monetary sums.
Technologies Used
Technology	Purpose
API-Football	Original soccer transfer data source
MongoDB	Storage of collected transfer records
Python and pandas	Data cleaning, preprocessing, and exploratory analysis
Jupyter Notebook	Data preparation and analysis environment
D3.js (v7)	Interactive geographic visualization and filtering
HTML, CSS, JavaScript	Dashboard structure, styling, and functionality
GeoJSON	World map geographic boundaries


**How to Run Locally**
1. Download or clone the project repository.
2. Open a terminal in the folder containing index.html.
3. Start a local web server using Python 3:
   python3 -m http.server 8000
4. Open http://localhost:8000 in your browser.
5. Select a league and club, adjust the filters, and click transfer connections to explore individual players.
An internet connection is required to load D3.js and the remote world GeoJSON file. No MongoDB connection, API key, or additional API-Football requests are required to run the dashboard with the provided CSV files. Use a local server rather than opening the HTML file directly so the browser can load the CSV datasets correctly.

**Limitations**
- The dashboard uses available transfer records, not a complete historical record of every soccer transfer.
- Only transfers with known coordinates for both clubs can appear on the map. Records involving unmapped clubs may still appear in individual player histories.
- League membership is based on the 2025–26 reference rosters rather than each club's historical league membership at the time of transfer.
- The year filter represents calendar years, not formal soccer seasons.
- Missing transfer fees limit the completeness of spending calculations. A disclosed fee total is not necessarily the actual total expenditure.
- Club coordinates are approximate, and clubs sharing a location may overlap.
- Multiple transfers between the same clubs can produce overlapping arcs, making individual records difficult to distinguish in dense views. Filters and zooming help reduce this issue.
- Player details focus on transfer history, not on-field performance statistics such as goals or assists.
References
- API-Football / API-Sports — original transfer data source.
- D3.js — visualization library.
- D3 Graph Gallery — geographic visualization resource.
- World GeoJSON — D3 Graph Gallery repository — geographic boundaries loaded by the application.
- MongoDB — database technology.
- pandas — Python data preprocessing library.
