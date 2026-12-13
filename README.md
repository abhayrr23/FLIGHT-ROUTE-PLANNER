# FLIGHT-ROUTE-PLANNER
Finds the best flight route between two airports using graph algorithms. Choose whether "best" means cheapest, fastest or shortest, limit the number of stops, avoid specific airports, and compare alternatives on a map.

Problem

Direct flights often do not exist, and the cheapest connection is rarely the fastest. This planner models airports as a graph and searches it to answer "how do I get from A to B?" under different priorities.

Features
Dijkstra's algorithm with a stop limit (searches over airport + flights taken states)
Three criteria: price, duration (includes a 90 minute layover per connection), distance
Top N alternatives for any trip, sorted by your criterion
Avoid airports (e.g. skip a hub)
Compare mode: cheapest vs fastest vs shortest side by side
Route map (--map) and network analysis of hubs and fares
Helpful errors, e.g. typing MXE suggests MEX
7 unit tests, including a check that Dijkstra matches brute force on every airport pair
Data

21 airports (India, Gulf, Europe, Asia, USA, Mexico) and 146 directed flights. Distances are real great-circle distances. Prices and durations are illustrative (derived from distance with seeded random variation), not real airline fares. Regenerate with python make_data.py.

Project Structure
planner.py        graph search (Dijkstra, all-routes search, compare)
main.py           command line interface
visualize.py      route map drawing
analysis.py       hub detection and fare analysis
make_data.py      creates the airport and route data
data/             airports.csv, routes.csv
test_planner.py   unit tests
images/           generated maps and charts
How to Run
bash
pip install -r requirements.txt
python main.py --list                              # all airports
python main.py DEL MEX                             # cheapest route, up to 2 stops
python main.py DEL MEX --by duration               # fastest route
python main.py DEL MEX --top 3 --max-stops 3 --map # 3 options and a map
python main.py IXC MEX --avoid DXB                 # avoid an airport
python main.py DEL MEX --compare                   # cheapest vs fastest vs shortest
python analysis.py DEL                             # hubs and fares from Delhi
python -m unittest                                 # run tests
Sample Results

Delhi (DEL) to Mexico City (MEX), up to 2 stops

Priority	Route	Price	Total time
Cheapest	DEL > JFK > IAH > MEX	$1,227	23h 09m
Fastest	DEL > JFK > MEX	$1,235	20h 53m
Shortest distance	DEL > JFK > MEX	$1,235	20h 53m

Paying only $8 more saves about 2 hours 16 minutes here, which is the kind of trade-off the compare mode is built to show.

Network analysis: DEL is the biggest hub (17 direct routes), followed by DXB and BOM (12 each).

Route map Network analysis

How It Works

Airports are nodes and flights are weighted edges. Dijkstra's algorithm always expands the cheapest unexplored route first. Because the number of stops is limited, each state is (airport, flights taken) rather than just the airport. For duration, a layover penalty is added for every connection.

Testing

Tests confirm that Dijkstra's answer equals the best of all possible routes for all 420 airport pairs and 3 criteria, stop limits are respected, avoided airports never appear, alternatives are sorted and distinct, duration includes layovers, and bad input gives clear errors.

Limitations
Prices and durations are synthetic, with no live fares, schedules or seat availability.
Layovers are a fixed 90 minutes, and flights are assumed to run at all times.
The map draws straight lines on a latitude and longitude plot, not curved great-circle paths.
Future Work
Real schedules (departure times) and layover feasibility
Live fare data through an airline API
Interactive web map (Streamlit or Folium)
Multi-criteria scoring (price + time + comfort)
