import redis
import threading
import json

from os import environ, path
from dotenv import load_dotenv

from pypmml import Model
import knime

from dash import Dash, dcc, html, Input, Output
import plotly.graph_objects as go
import pandas as pd

# Visualization
CSV_TEMP = "/dapi/data/temp.csv"
CSV_PATH    = "/dapi/data/mysql.csv"
MODEL_PATH  = "/dapi/dynmodel.pmml"
KNIME_PATH  = "/dapi/knime_5.8.4/knime" 
WORKSPACE_PATH  = "/dapi/knime-workspace"
WORKFLOW_PATH   = "knime8"


product = pd.DataFrame()
current_figure = go.Figure()
allowed = threading.Event()
allowed.set()

# Dash Setup
app = Dash(
    "Visualização",
    url_base_pathname="/dash/"
)

app.layout = lambda: html.Div([
    html.H1("Erros x Tempo"),
    dcc.Graph(id="live-plot", figure=current_figure),
    html.Pre(id="debug-output"),
    dcc.Interval(
        id="plot-update",
        interval=60000,
        n_intervals=20000
    )
])


# Visualization Methods
def redis_env():
    load_dotenv()
    psswrd  = environ.get('REDIS_PASSWORD')
    host    = environ.get('REDIS_HOST')
    return (psswrd, host)



# Initial Plot
def visualizate():
    global current_figure
    transform = {"cluster_0": "red", "cluster_1": "blue", "cluster_2":"green"}

    #Entrada: Banco de Dados (datetime)
    initial = pd.read_csv(CSV_PATH, sep=",",  encoding = "ISO-8859-1")
    reset_csv(CSV_TEMP)

    initial['time'] = (pd.to_datetime(initial['time'], format="ISO8601", utc=True).astype('int64') / 1000000000).astype('int64')
    initial.drop(columns=['time_s'], inplace=True)

    product = execute_knime8(initial) 
    clusterize(product)

    fx = go.Figure()

    for cluster, color in transform.items():
        subset = product[product["Cluster"] == cluster]

        fx.add_trace(
            go.Scatter(
                x=subset["TempoOriginal"].tolist(),
                y=subset["ErrosOriginal"].tolist(),
                mode="markers",
                name=str(cluster),
                marker={
                    "color": color,
                    "size": subset["Performance"].clip(lower=1).tolist(),
                    "sizemode": "area",
                    "sizeref": max(product["Performance"].max(), 1) / 30,
                    "sizemin": 4
                }
            )
        )
    fx.update_layout(
        title="ErrosxTempo",
        xaxis_title="TempoOriginal",
        yaxis_title="ErrosOriginal",
        xaxis={"range": [0, 1100]},
        yaxis={"range": [0, 120]}
    )
    current_figure = fx



# Input new data
@app.callback(
        Output('live-plot', 'figure'),
        Input('plot-update', 'n_intervals')
)
def input_data(n_intervals):

    global current_figure

    data = pd.read_csv(CSV_TEMP, sep=",", encoding="ISO-8859-1")

    if (len(data) == 0):
        return current_figure
    
    try:
        data['correct'] = data['correct'].astype(bool)
        data = execute_knime8(data)
        print("Knime Excuted Sucessfully")
        clusterize(data)

        ndata = {
            "x": [],
            "y": [],
            "marker.size": []
        }   

        for i, cluster in enumerate(["cluster_0", "cluster_1", "cluster_2"]):
            subset = data[data["Cluster"] == cluster]
            
            current_figure.data[i].x += tuple(subset['TempoOriginal'].to_list())
            current_figure.data[i].y += tuple(subset['ErrosOriginal'].to_list())
            current_figure.data[i].marker.size += tuple(subset['Performance'].to_list())

            #ndata["x"].append(subset["TempoOriginal"].to_list())
            #ndata["y"].append(subset["ErrosOriginal"].to_list())
            #ndata["marker.size"].append(subset["Performance"].to_list())

        reset_csv(CSV_TEMP)

    except ValueError:
        return current_figure
    
    return current_figure


# DEBUG
@app.callback(
        Output("debug-output", "children"),
        Input("live-plot", 'extendData')
)
def show_update(data):
    return repr(data)


# Data Mining
def execute_knime8(data):
    knime.executable_path = KNIME_PATH    
    with knime.Workflow(workflow_path=WORKFLOW_PATH, workspace_path=WORKSPACE_PATH) as kwf:

        # Input CSV teste
        kwf.data_table_inputs[0] = data

        kwf.save_after_execution = True
        kwf.execute()
        output = kwf.data_table_outputs[0]
    return output
def clusterize(data):
    model = Model.load(MODEL_PATH)
    clusterized = data.apply(lambda row: model.predict(row), axis=1) #formato JAVA
    
    data["Cluster"] = clusterized["cluster_name"]



# CSV operations
def add_to_csv(csvfile, data):    
    columns = [
        "id", "messageType", "time", "playerID",
        "gameID", "resourceID", "word", "correct",
        "timeEvent", "timeType", "level"
    ]

    # [data] devido ao envio linha a linha
    add = pd.DataFrame([data])
    add = add.reindex(columns=columns)

    add.to_csv(
        csvfile,
        mode= "a",
        header= not path.exists(csvfile) or path.getsize(csvfile) == 0,
        index= False
    )
def reset_csv(csvfile):
    newdata = pd.DataFrame(
        columns=["id","messageType","time","playerID","gameID","resourceID","word","correct","timeEvent","timeType","level"]
    )

    newdata.to_csv(csvfile, index=False)


# Redis Setup
def redis_consumer():
    passwd, hr = redis_env()
    comns = redis.Redis(host=hr, port=6379, decode_responses=True)
    tries = 3

    while (allowed.is_set()):
        try:
            # Chegando como Json
            message = comns.blpop(passwd, 1)
    
        except redis.exceptions.TimeoutError:
            # Reconnect
            if (tries == 0):
                comns.close()
                return 1

            tries -= 1
            continue

        if (message == None):
            continue
    
        _, datain = message
        add_to_csv(CSV_TEMP, json.loads(datain))

    comns.close()
    return 0


if __name__ == "__main__":
    t1 = threading.Thread(target=redis_consumer, daemon=True)
    t1.start()

    visualizate()

    app.run(host="0.0.0.0", port=5000)

    allowed.clear()
    t1.join()


