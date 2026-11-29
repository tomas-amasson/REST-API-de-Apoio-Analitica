from flask import Flask, request, jsonify, make_response, redirect
from flask_sqlalchemy import SQLAlchemy
from os import environ
from dotenv import load_dotenv
import datetime

from marshmallow_sqlalchemy import SQLAlchemySchema
from marshmallow import fields

import pandas as pd


import redis
import json
interests = ["TimeStatsMessage", "WordValidationMessage"]

# Deve ser retirado ao final dessa etapa
from pypmml import Model


# Database
MAX_STR = 30



def get_uri():
    uri = ''
    load_dotenv()


    psswrd = environ.get('MYSQL_ROOT_PASSWORD')
    host = environ.get("MYSQL_HOST")
    db = environ.get("MYSQL_DATABASE")

    uri = "mysql+pymysql://root:" + psswrd + '@' + host + '/' + db
    print(uri)
    return uri

def redis_env():
    load_dotenv()
    psswrd  = environ.get('REDIS_PASSWORD')
    host    = environ.get('REDIS_HOST')
    return (psswrd, host)


# Redis Setup
_, rh = redis_env()
comns = redis.Redis(host=rh, port=6379, decode_responses=True)

# Flask Setup
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = get_uri()
db = SQLAlchemy(app)


class Message(db.Model):
    __tablename__ = "message"
    id = db.Column(db.Integer, primary_key= True)
    messageType = db.Column(db.String(MAX_STR), nullable= False)
    time = db.Column(db.DateTime, nullable=False)
    time_s = db.Column(db.DateTime, nullable=False)
    playerID = db.Column(db.Integer, nullable= False)
    gameID = db.Column(db.Integer, nullable= False)
    resourceID = db.Column(db.Integer, nullable= False)

    __mapper_args__ = {
        'polymorphic_identity': "Message",
        'polymorphic_on': messageType
    }

    def __init__(self, messageType, time, playerID, gameID, resourceID):
        self.messageType = messageType
        self.time = time - datetime.timedelta(hours=3)
        self.time_s = datetime.datetime.now()
        self.playerID = playerID
        self.gameID = gameID
        self.resourceID = resourceID

    def create(self):
        db.session.add(self)
        db.session.commit()
        return self
    
    @classmethod
    def extract_message(cls, data):
        return cls(data['messageType'], data['time'], data['playerID'], data['gameID'], data['resourceID'])

class Message_Schema(SQLAlchemySchema):
    class Meta(SQLAlchemySchema.Meta):
        model = Message
        sqla_session = db.session
        load_instance = True

    id = fields.Integer(dump_only= True)
    messageType = fields.String(required= True)
    time = fields.DateTime(required=True, format="timestamp")
    playerID = fields.Integer(required= True)
    gameID = fields.Integer(required= True)
    resourceID = fields.Integer(required= True)



class PlayGameMessage(Message):
    __tablename__ = "play_game_message"
    id = db.Column(db.Integer, db.ForeignKey("message.id", ondelete="CASCADE"), primary_key= True)

    __mapper_args__ = {
        'polymorphic_identity': 'PlayGameMessage'
    }

    def __init__(self, messageType, time, playerID, gameID, resourceID):
        super().__init__(messageType, time, playerID, gameID, resourceID)

    @classmethod
    def extract(cls, data: dict):
        return cls(data['messageType'], data['time'], data['playerID'], data['gameID'], data['resourceID'])
        

class PlayGameMessage_Schema(Message_Schema):
    class Meta(Message_Schema.Meta):
        model = PlayGameMessage

    # timeType = fields.Integer(required= True)



class GameModeMessage(Message):
    __tablename__ = "game_mode_message"
    id = db.Column(db.Integer, db.ForeignKey("message.id", ondelete="CASCADE"), primary_key= True)
    gameMode = db.Column(db.Integer)

    __mapper_args__ = {
        'polymorphic_identity': 'GameModeMessage'
    }

    def __init__(self, messageType, time, playerID, gameID, resourceID, gameMode):
        super().__init__(messageType, time, playerID, gameID, resourceID)
        self.gameMode = gameMode

    @classmethod
    def extract(cls, data: dict):
        return cls(data['messageType'], data['time'], data['playerID'], data['gameID'], data['resourceID'], data['gameMode'])
        


class GameModeMessage_Schema(Message_Schema):
    class Meta(Message_Schema.Meta):
        model = GameModeMessage

    gameMode = fields.Integer(required= True)

class CaseSelectedMessage(Message):
    __tablename__ = "case_selected_message"
    id = db.Column(db.Integer, db.ForeignKey("message.id", ondelete="CASCADE"), primary_key= True)
    caseID = db.Column(db.Integer)

    __mapper_args__ = {
        'polymorphic_identity': 'CaseSelectedMessage'
    }

    def __init__(self, messageType, time, playerID, gameID, resourceID, caseID):
        super().__init__(messageType, time, playerID, gameID, resourceID)

        self.caseID = caseID

    @classmethod
    def extract(cls, data: dict):
        return cls(data['messageType'], data['time'], data['playerID'], data['gameID'], data['resourceID'], data['caseID'])
        
        

class CaseSelectedMessage_Schema(Message_Schema):
    class Meta(Message_Schema.Meta):
        model = CaseSelectedMessage

    caseID = fields.Integer(required= True)
    
    


class PowerUpMessage(Message):
    __tablename__ = "power_up_message"

    id = db.Column(db.Integer, db.ForeignKey("message.id", ondelete="CASCADE"), primary_key= True)
    powerupType = db.Column(db.Integer)
    powerup = db.Column(db.Boolean)
    powerupUtilizado = db.Column(db.Integer)

    __mapper_args__ = {
        'polymorphic_identity': 'PowerUpMessage'
    }
    
    def __init__(self, messageType, time, playerID, gameID, resourceID, powerupType, powerup, powerupUtilizado):
        super().__init__(messageType, time, playerID, gameID, resourceID)

        self.powerupType = powerupType
        self.powerup = powerup
        self.powerupUtilizado = powerupUtilizado

    @classmethod 
    def extract(cls, data: dict):
        return cls(data['messageType'], data['time'], data['playerID'], data['gameID'], data['resourceID'], data['powerupType'], data['powerup'], data['powerupUtilizado'])
        
        

class PowerUpMessage_Schema(Message_Schema):
    class Meta(Message_Schema.Meta):
        model = PowerUpMessage
    
    powerupType = fields.Integer(required= True)
    powerup = fields.Boolean(required= True)
    powerupUtilizado = fields.Integer(required= True)


class CaseDetailsMessage(Message):
    __tablename__ = "case_details_message"

    id = db.Column(db.Integer, db.ForeignKey("message.id", ondelete="CASCADE"), primary_key= True)
    powerup = db.Column(db.Boolean)
    detalhesUtilizado = db.Column(db.Integer)
    
    __mapper_args__ = {
        'polymorphic_identity': 'CaseDetailsMessage'
    }

    def __init__(self, messageType, time, playerID, gameID, resourceID, powerup, detalhesUtilizado):
        super().__init__(messageType, time, playerID, gameID, resourceID)

        self.powerup = powerup
        self.detalhesUtilizado = detalhesUtilizado


    @classmethod 
    def extract(cls, data: dict):
        return cls(data['messageType'], data['time'], data['playerID'], data['gameID'], data['resourceID'], data['powerup'], data['detalhesUtilizado'])
        


class CaseDetailsMessage_Schema(Message_Schema):
    class Meta(Message_Schema.Meta):
        model = CaseDetailsMessage
    
    powerup = fields.Boolean(required= True)
    detalhesUtilizado = fields.Integer(required= True)


# Basicamente igual ao WordValidationMessage
# Generalizar:
# Padronizar os nomes dos campos a serem enviados (word, correct)
# O campo MessageType identifica o tipo de mensagem

class WordSendMessage(Message):
    # Unificação entre WordSendMessage e WordValidationMessage

    __tablename__ = "word_send_message"

    id = db.Column(db.Integer, db.ForeignKey("message.id", ondelete="CASCADE"), primary_key=True)
    palavraDigitada    = db.Column(db.String(MAX_STR))
    palavraCorreta = db.Column(db.Boolean)
    palavraEsperada  = db.Column(db.String(MAX_STR))

    __mapper_args__ = {
            'polymorphic_identity': 'WordSendMessage'
    }

    def __init__(self, messageType, time, playerID, gameID, resourceID, palavraDigitada, palavraCorreta, palavraEsperada):
        super().__init__(messageType, time, playerID, gameID, resourceID)
        self.palavraDigitada    = palavraDigitada
        self.palavraCorreta = palavraCorreta
        self.palavraEsperada  = palavraEsperada

    @classmethod 
    def extract(cls, data: dict):
        return cls(data['messageType'], data['time'], data['playerID'], data['gameID'], data['resourceID'], data['palavraDigitada'], data['palavraCorreta'], data['palavraEsperada'])

class WordSendMessage_Schema(Message_Schema):
    class Meta(Message_Schema.Meta):
        model = WordSendMessage

    palavraDigitada   = fields.String(required=True)
    palavraCorreta = fields.Boolean(required= True)
    palavraEsperada  = fields.String(required=True)

class WordValidationMessage(Message):
    
    __tablename__ = "word_validation_message"

    __mapper_args__ = {
    "polymorphic_identity":"WordValidationMessage"
    }

    id      = db.Column(db.Integer, db.ForeignKey("message.id", ondelete="CASCADE"), primary_key=True)
    word    = db.Column(db.String(MAX_STR))
    correct = db.Column(db.Boolean)

    def __init__(self, messageType, time, playerID, gameID, resourceID, word, correct):
            super().__init__(messageType, time, playerID, gameID, resourceID)
            self.word    = word
            self.correct = correct
        

class WordValidationMessage_Schema(Message_Schema):
    class Meta(Message_Schema.Meta):
        model = WordValidationMessage

    word = fields.String(required=True)
    correct = fields.Boolean(required=True)


class TimeStatsMessage(Message):
    __tablename__ = "time_stats_message"

    id = db.Column(db.Integer, db.ForeignKey("message.id", ondelete="CASCADE"), primary_key= True)
    timeEvent   = db.Column(db.Integer, nullable = False)
    timeType    = db.Column(db.Integer, nullable = False)
    level       = db.Column(db.String(MAX_STR), nullable = True)

    __mapper_args__ = {
        'polymorphic_identity': 'TimeStatsMessage'
    }

    def __init__(self, messageType, time, playerID, gameID, resourceID, timeEvent, timeType, level):
        super().__init__(messageType, time, playerID, gameID, resourceID)
       
        self.timeEvent = timeEvent
        self.timeType = timeType
        if (level != ''):
            self.level = level
        else:
            self.level = 'None'

    def create(self):
        db.session.add(self)
        db.session.commit()
        return self

    @classmethod 
    def extract(cls, data: dict):
        return cls(data['messageType'], data['time'], data['playerID'], data['gameID'], data['resourceID'], data['timeEvent'], data['timeType'], data['level'])

class TimeStatsMessage_Schema(Message_Schema):
    class Meta(Message_Schema.Meta):
        model = TimeStatsMessage
        
    timeEvent = fields.Integer(required= True)
    timeType = fields.Integer(required= True)
    level = fields.String(required= False)

def select(data):
    #informação de entrada

    #criação da classe selecionada
    messages = {"Message": lambda: (Message, Message_Schema), "PlayGameMessage": lambda: (PlayGameMessage, PlayGameMessage_Schema), "GameModeMessage": lambda: (GameModeMessage, GameModeMessage_Schema), "CaseSelectedMessage": lambda: (CaseSelectedMessage, CaseSelectedMessage_Schema), "PowerUpMessage": lambda: (PowerUpMessage, PowerUpMessage_Schema), "CaseDetailsMessage": lambda: (CaseDetailsMessage, CaseDetailsMessage_Schema), "WordSendMessage": lambda: (WordSendMessage, WordSendMessage_Schema), "WordValidationMessage": lambda: (WordValidationMessage, WordValidationMessage_Schema), "TimeStatsMessage": lambda: (TimeStatsMessage, TimeStatsMessage_Schema)}
    
    
    cms, schm = messages[data['messageType']]()
    return cms, schm

@app.route('/api', methods= ['GET'])
def get():
    all_messages = Message.query.all()
    message_schema = Message_Schema(many= True)
        
    messages = message_schema.dump(all_messages)
        
    idx = 0
    for e in messages:
        cms, schm = select(e)
        specific = cms.query.filter(cms.id == e['id']).all()
        specific = schm(many= True).dump(specific)
                 
        messages[idx] = specific[0]
        idx += 1
    
    return make_response(jsonify({"messages": messages}))


@app.route('/api/<int:id>', methods= ['GET'])
def get_id(id: int):
    message_id = Message.query.filter(Message.id == id).first()
    message_schema = Message_Schema()

    father_message = message_schema.dump(message_id)

    if (message_id == None):
        return make_response(f"Message not found.\nid = {id}")

    cms, schm = select(father_message)
    specific_messages = cms.query.filter(cms.id == id).first()
    children_message = schm().dump(specific_messages)

    return make_response(jsonify({"message": children_message | father_message}))

@app.route('/api/<int:id>', methods= ['DELETE'])
def delete_id(id: int):
    general = Message.query.filter(Message.id == id).first()
    dumped = Message_Schema().dump(general)

    cms, schm = select(dumped)
    specific = cms.query.filter(cms.id == id).first()
    sdumped = schm().dump(specific)
    
    db.session.delete(general)
    db.session.commit()

    return make_response(jsonify(sdumped))


@app.route('/api', methods= ['POST'])
def post():
    data_in = request.get_json()
    scls, sschm = select(data_in)

    message_schema = sschm()
    message = message_schema.load(data_in)

    db.session.add(message)
    db.session.commit()

    result = message_schema.dump(message)

    #filtrar mensagens de interesse para o knime
    if (result['messageType'] in interests):
        
        try:
            # Redis não aceita bool
            result['correct'] = int(result['correct'])
        except KeyError:

            # Para mensagens incompatíveis
            result['correct']   = "None"
            result['word']      = "None"

        # Exclusivo para TimeStatsMessage :(
        try:
            result['timeEvent']
        except KeyError:
            result['timeEvent'] = "None"
            result['timeType']  = "None"
            result['level']     = "None"
        
        rpsswd, _ = redis_env()
        comns.rpush(rpsswd, json.dumps(result))

    return make_response(jsonify({"message": result}), 201)

@app.route('/api/<int:id>', methods= ['PUT'])
def put(id: int):
    update = request.get_json()

    general = Message.query.filter(Message.id == id).first()
    dumped = Message_Schema().dump(general)

    cms, schm = select(dumped)
    specific = cms.query.filter(cms.id == id).first()
    sdumped = schm().dump(specific)

    for att in cms.__dict__.keys():
        if (update.get(att)):
            sdumped[att] = update.get(att)

    # remove id -> não controlado pelo usuario
    del sdumped['id']
    
    schm().load(sdumped, instance= specific, session= db.session)
    db.session.commit()

    return make_response(jsonify([sdumped]))



    #fx.update_layout(
    #    title="ErrosxTempo",
    #    xaxis_title="TempoOriginal",
    #    yaxis_title="ErrosOriginal",
    #    xaxis={"range": [0, 1100]},
    #    yaxis={"range": [0, 120]}
    #)

    #dash_app.layout = html.Div([
    #    html.H1("Erros x Tempo"),
    #    dcc.Graph(id="live-plot", figure=fx),
    #    html.Pre(id="debug-output"),
    #    dcc.Interval(id="plot-update", interval=120000, n_intervals=20000)
    #])

    #return fx.to_html(full_html=True, include_plotlyjs="cdn")







#@dash_app.callback(
#        Output("live-plot", "figure"),
#        Input("plot-update", "n_intervals")
#)
#def update_graph(n_intervals):
#    return current_figure


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=5000, debug= True)
    comns.close()
