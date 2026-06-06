from flask import Flask
import os
# Import the datetime module
from datetime import datetime
import logging
import flask_monitoringdashboard as dashboard
import json

default_static_url_path = './static/'
"""
app = Flask(__name__, static_url_path='/')
dashboard.bind(app)
"""

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def hello():
    main_article = ""
    paths = []
    for path, currentDirectory, files in os.walk(default_static_url_path):
        path = path.replace(default_static_url_path, '')
        if path.isnumeric():
            paths.append(path)

    # Sort the list in ascending order of dates
    paths.sort(key = lambda date: datetime.strptime(date, '%d%m%Y'), reverse = True)

    # display the 7 first elements
    for path in paths[:7]:
    #for path in paths:
    
        main_title = path
        str_article="<h2 class=\"post-link\">" + main_title + "</a></h2>"
        
        try:
            data = json.load(open("/app/static/" + path + "/response.json"))
        except Exception as e:
            logger.warning(f"Failed to load prediction data for {path}: {e}")
            continue
            
        try:
            data_infos = json.load(open("/app/data_cturf/" + path + "/infos.json"))
        except Exception as e:
            logger.debug(f"No race info data for {path}: {e}")
            data_infos = {}
            
    
        
        #####################################
        maxRatio = 0
        secondMaxRatio = 0
        maxRatioDelta = 0
        reunionToPlay = ""
        circuitToPlay = ""
        for reunion in data:
            for circuit in data[reunion]:
                for selected_horse in data[reunion][circuit]["horses"]:
                    if maxRatio < selected_horse["rel_prob"][1]:
                        secondMaxRatio = maxRatio
                        maxRatio = selected_horse["rel_prob"][1]
                        
                if maxRatioDelta < maxRatio - secondMaxRatio:
                    maxRatioDelta = maxRatio - secondMaxRatio
                    reunionToPlay = reunion
                    circuitToPlay = circuit
                    
            reunion = reunionToPlay
            circuit = circuitToPlay

            if not reunion:
                continue
            if not circuit:
                continue
                
        #####################################
        
        cturf_link = ""
        if reunion in data_infos:
            if circuit in data_infos[reunion]:
                cturf_link = \
                "<a href=\"" + data_infos[reunion][circuit]['pronos'] + "\" target=\"_blank\" title=\"Le pronostic de la course\">Pronos</a> -- " \
                "<a href=\"" + data_infos[reunion][circuit]['resultats'] + "\" target=\"_blank\" title=\"Les résultats de la course\">Résultats</a>"

        if not cturf_link:
            cturf_link = \
            "<a href=\"https://www.canalturf.com/courses_archives.php?date=" + path[4:8] + "-" + path[2:4] + "-" + path[0:2] + "\" target=\"_blank\" title=\"Archives des courses\">-- Archives --</a>"

        ###################
        ## funky text
        if 'commentaire' in data[reunion][circuit]:
            str_commentaire = str(data[reunion][circuit]['commentaire'])
        else:
            str_commentaire = "Sans commentaire"
        ###################

        str_url = str(data[reunion][circuit]["url"])
        str_article = str_article + "<div><a href=\"" + str_url + "\" target=\"_blank\"><b>" + reunion + circuit + "</b></a>: " + str_commentaire
        str_article = str_article + "<br>" + cturf_link

        xValuesData = []
        yValuesData = []
        barColorsData = []
        maxRatio = 0
        for selected_horse in data[reunion][circuit]["horses"]:
            xValuesData.append(selected_horse["numPmu_query"])
            yValuesData.append(selected_horse["rel_prob"][1])
            if maxRatio < selected_horse["rel_prob"][1]:
                maxRatio = selected_horse["rel_prob"][1]

        best_horse = ""
        for selected_horse in data[reunion][circuit]["horses"]:
            if maxRatio == selected_horse["rel_prob"][1]:
                best_horse = selected_horse
                barColorsData.append("green")
            else:
                barColorsData.append("grey")

        str_article = str_article + "<div>" \
        "<canvas id=\"" + main_title + reunion + circuit + "Chart\" style=\"width:100%;max-width:600px\"></canvas>" \
        "<script>" \
        "var xValues = " + str(xValuesData) + "; " \
        "var yValues = " + str(yValuesData) + "; " \
        "var barColors = " + str(barColorsData) + "; " \
        "drawBarChart(\"" + main_title + reunion + circuit + "Chart\", \"Pronostics IA Canasson\", xValues, yValues, barColors)" \
        "</script>" \
        "</div>"

        if 'cribles' in best_horse:
            str_article = str_article + "<div><b>" + best_horse['nom_query'] + " (" + best_horse['numPmu_query'] + ")</b> - " + best_horse['cribles'] + "</div>"
        else:
            str_article = str_article + "<div>Sans commentaire</div>"

        str_article = str_article + "</div>"
        ##################################
        
        main_article = main_article + str_article

    return index_html.replace("{%MAINCASE%}", main_article)


import shutil
shutil.rmtree('generated', ignore_errors=True)

from git import Repo

# Get Git repository URL from environment variable (secure method)
GIT_REPO_URL = os.getenv('GIT_REPO_URL', 'git@github.com:mylittlecanasson/mylittlecanasson.github.io.git')

try:
    logger.info(f"Cloning repository from {GIT_REPO_URL}")
    Repo.clone_from(GIT_REPO_URL, "generated")
    logger.info("Successfully cloned repository")
except Exception as e:
    logger.error(f"Failed to clone repository: {e}")
    logger.warning("Proceeding without git repository clone. Static content will not be pushed.")

PATH_OF_GIT_REPO = r'generated'  # make sure .git folder is properly configured
COMMIT_MESSAGE = 'comment from python script'

def git_push():
    """Push generated content to GitHub Pages repository."""
    try:
        repo = Repo(PATH_OF_GIT_REPO)
        repo.git.add('--all')
        repo.index.commit(COMMIT_MESSAGE)
        origin = repo.remote(name='origin')
        origin.push()
        logger.info("Successfully pushed changes to repository")
    except Exception as e:
        logger.error(f'Error while pushing code: {e}')

# Load and generate pages
try:
    with open("index_template.html") as f:
        index_html = f.read()
        index_html = hello()
        
    with open("generated/index.html", 'w') as the_file:
        the_file.write(index_html)
    logger.info("Generated index.html")

    with open("about.html") as f:
        about_html = f.read()

    with open("generated/about.html", 'w') as the_file:
        the_file.write(about_html)
    logger.info("Generated about.html")
        
    with open("race.html") as f:
        race_html = f.read()

    with open("generated/race.html", 'w') as the_file:
        the_file.write(race_html)
    logger.info("Generated race.html")
        
    with open("contact.html") as f:
        contact_html = f.read()

    with open("generated/contact.html", 'w') as the_file:
        the_file.write(contact_html)
    logger.info("Generated contact.html")

    # Only attempt git push if repository was successfully cloned
    if os.path.exists(PATH_OF_GIT_REPO):
        git_push()
    else:
        logger.warning("Git repository not available, skipping push")
        
except Exception as e:
    logger.error(f"Error during page generation: {e}")

"""
@app.route('/')
def index():
    return index_html;

@app.route('/about.html')
def about():
    return about_html

@app.route('/race.html')
def race():
    return race_html

@app.route('/contact.html')
def contact():
    return contact_html

@app.route('/<path:path>')
def static_file(path):
    return app.send_static_file(path)

if __name__ == '__main__':
#    app.run(host='0.0.0.0', ssl_context='adhoc')
    app.run(host='0.0.0.0', ssl_context=('/cert.pem', '/key.pem'))
"""
