

URL="http://localhost:5000/api"
Numero=0

while [ 1 ]
do
	PalavraIncorreta="Erro $Numero"
	PalavraCorreta="Acerto $Numero" 
	
	Par=$(( Numero % 2 ))

	curl -H "Content-Type: application/json" -X POST "$URL" -d "{\"messageType\":\"TimeStatsMessage\", \"time\":$(( 1787492280 + Numero )), \"playerID\":$Numero, \"gameID\":1, \"resourceID\":3, \"timeEvent\":1, \"timeType\":0, \"level\":\"1\"}"

	curl -H "Content-Type: application/json" -X POST "$URL" -d "{\"messageType\":\"WordValidationMessage\", \"time\":$(( 1787492280 + Numero + 1)), \"playerID\":$Numero, \"gameID\":1, \"resourceID\":3, \"word\":\"$PalavraIncorreta\", \"correct\":$Par}"

	curl -H "Content-Type: application/json" -X POST "$URL" -d "{\"messageType\":\"TimeStatsMessage\", \"time\":$(( 1787492280 + Numero + ( RANDOM % 300 + 10 ))), \"playerID\":$Numero, \"gameID\":1, \"resourceID\":3, \"timeEvent\":1, \"timeType\":1, \"level\":\"1\"}"


	sleep 0.3

	Numero=$(( Numero + 1 ))
done
