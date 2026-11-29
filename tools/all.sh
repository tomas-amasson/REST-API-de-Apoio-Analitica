docker cp ../../../../../Downloads/backup.sql testes-db-1:/backup.sql
docker exec -i testes-db-1 bash -c "mysql -u root -proot flaskdb < /backup.sql"
#sudo docker exec -it testes-db-1 mysql -u root -p