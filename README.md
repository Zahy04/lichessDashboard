# Lichess Report Dashboard

Lichess Report Dashboard is a Python-based web application that analyzes chess games from Lichess.org. Developed as a semestral project for the BI-PYT course at CTU-FIT, this application fetches user game data via API and visualizes statistics regarding openings, endgames, tactics, and time management using interactive graphs.


**Running the application**

To run this project, you first need to install the required Python packages listed in the **requirements.txt** file:

`pip install -r requirements.txt`

Then, start the server by executing the file:

`python src/main.py`


**Running Tests**

To run the tests for the data processing logic, navigate to the root folder and execute the test suite. Tests are implemented using a standard Python testing framework pytest, you can run the tests as follows:

`pytest`


**Dashboard controls**
| Input/Element | Description |
| ------ | ------ |
| **Username** | Enter the Lichess username (e.g., Zahy13, DrNykterstein, EricRosen, penguingim1 ) |
| **Time Control** | Select the game type (Blitz, Rapid, Bullet, Classical) |
| **Game Count** | Slider to select how many recent games to analyze (10-100) |
| **Load Button** | Fetches data and updates all graphs |


**Data Sources:**
- Game data provided by [Lichess API](https://lichess.org/api)

**API Token (Optional)**
The application works in anonymous mode by default. However, using a Personal API Token is recommended to avoid rate-limiting (Error 429) and to fetch data faster.
- You can generate a token in your Lichess settings Profile-> Edit profile -> API access tokens -> + -> Create.
- Place it in a file named `apitoken.py` as `API_TOKEN = "your_token_here"`.

**Libraries used:**
- Dash & Plotly (Visualization)
- Python-chess (Move logic)
- Pandas & NumPy (Data manipulation)


Author
Roman Zahrádka
Email: zahrarom@fit.cvut.cz