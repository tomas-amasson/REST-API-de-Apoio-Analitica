from sys import argv
import os
import collections
import knime
import datetime

from dash import Dash, dcc, html, Input, Output
from pypmml import Model

import plotly.graph_objects as go
import matplotlib.pyplot as plt
import pandas as pd

CSV_TEMP = "off.csv"

CSV_PATH    = "mysql.csv"
MODEL_PATH  = "../../decisao/Cluster/dynmodel.pmml"
KNIME_PATH  = "/home/tomas/Documents/pp/IC-Delano/Knime/knime_5.8.4/knime" 
WORKSPACE_PATH  = "/home/tomas/knime-workspace"
WORKFLOW_PATH   = "knime8"

product = pd.DataFrame()
transform = {"cluster_0": "red", "cluster_1": "blue", "cluster_2":"green"}

app = Dash("Visualização")


def main():

    knime.executable_path = KNIME_PATH    
    use_csv = CSV_PATH

    try:
        use_csv = argv[1]
    except IndexError:
        pass

    #Entrada: Banco de Dados
    initial = pd.read_csv(use_csv, sep=",",  encoding = "ISO-8859-1")


    #initial['time'] = (pd.to_datetime(initial['time'], format="ISO8601", utc=True).astype('int64') / 1000000000).astype('int64')
    #initial['time_s'] = (pd.to_datetime(initial['time_s'], format="ISO8601", utc=True).astype('int64') / 1000000000).astype('int64')
    initial['time'] = (pd.to_datetime(initial['time'], format="ISO8601", utc=True).astype('int64') / 1000000000).astype('int64')
    initial.drop(columns=['time_s'], inplace=True)
    #print(f"Initializing with \n{initial}")

 
    product = execute_knime8(initial) 
    print(product)

    clusterize(product)

    # CSV temporário
    #reset_csv(CSV_TEMP)



    # Estático
    #fx = px.scatter(
    #    product,
    #    title="Erros x Tempo",
    #    x="TempoOriginal", y="ErrosOriginal",
    #    size="Performance",
    #    color="Cluster",
    #    color_discrete_map=transform,
    #    category_orders={"Cluster": ["cluster_0", "cluster_1", "cluster_2"]},
    #    range_x = [0, 1100],
    #    range_y = [-10, 120]
    #)

    fx = go.Figure()

    for cluster, color in transform.items():
        subset = product[product["Cluster"] == cluster]

        fx.add_trace(
            go.Scatter(
                x=subset["TempoOriginal"].tolist(),
                y=subset["ErrosOriginal"].tolist(),
                mode="markers",
                name=cluster,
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
        title="Erros x Tempo",
        xaxis_title="TempoOriginal",
        yaxis_title="ErrosOriginal",
        xaxis={"range": [0, 1100]},
        yaxis={"range": [-10, 120]}
    )
    
        
    app.layout = html.Div([
            html.H1("Erros x Tempo"),

            dcc.Graph(id='live-plot', figure=fx),

            html.Pre(id="debug-output"),
            
            dcc.Interval(id='plot-update', interval=300000, n_intervals=30000)
            ])

@app.callback(
        Output('live-plot', 'extendData'),
        Input('plot-update', 'n_intervals')
)
def input_data(n_intervals):

    data = pd.read_csv(CSV_TEMP, sep=",", encoding="ISO-8859-1")
    try:
        data['correct'] = data['correct'].astype(bool)

        data = execute_knime8(data)
        clusterize(data)

        ndata = {
            "x": [],
            "y": [],
            "marker.size": []
        }   

        for cluster in ["cluster_0", "cluster_1", "cluster_2"]:
            subset = data[data["Cluster"] == cluster]
            ndata["x"].append(subset["TempoOriginal"].to_list())
            ndata["y"].append(subset["ErrosOriginal"].to_list())
            ndata["marker.size"].append(subset["Performance"].to_list())

        print(ndata)
        reset_csv(CSV_TEMP)

    except:
        return []
    
    return ndata, [0,1, 2]


@app.callback(
        Output("debug-output", "children"),
        Input("live-plot", 'extendData')
)
def show_update(data):
    return repr(data)



def execute_knime8(data):
    with knime.Workflow(workflow_path=WORKFLOW_PATH, workspace_path=WORKSPACE_PATH) as kwf:

        # Input CSV teste
        kwf.data_table_inputs[0] = data

        kwf.save_after_execution = True
        kwf.execute()

        return kwf.data_table_outputs[0] 

def clusterize(data):
    model = Model.load(MODEL_PATH)
    clusterized = data.apply(lambda row: model.predict(row), axis=1) #formato JAVA
    
    data["Cluster"] = clusterized["cluster_name"]

def add_to_csv(csvfile, data):
    add = pd.DataFrame([data])

    add.to_csv(
        csvfile,
        mode= "a",
        header= not os.path.exists(csvfile),
        index= False
    )

def reset_csv(csvfile):
    newdata = pd.DataFrame(
        columns=["id","messageType","time","time_s","playerID","gameID","resourceID","word","correct","timeEvent","timeType","level"]
    )

    newdata.to_csv(csvfile, index=False)
    

if __name__ == "__main__":
    main()
    app.run(debug=True, port=8082, use_reloader=False)


