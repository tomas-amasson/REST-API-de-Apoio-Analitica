cd testes
docker-compose up &
cd ../knime
touch novo_banco.sql
docker exec testes-db-1 mysqldump -u root -proot flaskdb > novo_banco.sql

