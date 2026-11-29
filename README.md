# flaskdb-knime

MYSQL db - docker
knime

## Requisitos

Para a inserção automática do backup no mysql é necessário:
    um diretório "dump" ao lado de docker-compose.yml, que possua o backup.sql 

```bash
mkdir dump
cp ~/caminho/backup.sql ./dump/.
```

Para rodar o Knime Analitics em tempo de execução, é necessário baixar o knime versão 5.8.4 na pasta testes/, este está disponível em:

https://www.knime.com/downloads/previous-versions?token=1795889129:189.7.87.239:f52cb3fc5f20828d7d1ed7aaa7f1b92331222d812b27c8661eabafeb87f71154

Ao fim, deve existir uma nova pasta dentro de testes/ nomeada de knime_5.8.4 a qual possui o executável e todos os produtos do download.


Baixe o Knime em: https://www.knime.com/downloads

Certifique que as portas (3306 e 3307) estão livres, umas vez que são utilizadas para a conexão docker (db) - knime

Também é necessário um arquivo ".env" com as seguintes informações:
- MYSQL_HOST=seu_host
- MYSQL_ROOT_PASSWORD=sua_senha
- MYSQL_DATABASE=seu_db

## Como Usar
No seu terminal, rode:

Para Linux:
```bash
sudo docker-compose up
```
Para Windows:
```bash
docker-compose up
```


## Opcionais

Caso queira adicionar um novo arquivo .sql ao banco, use o seguinte comando no diretório knime/
```bash
./add_database <dump final.sql> <arquivos.sql que compõem o dump ...>
```

Após isso retire o dump anterior, e, coloque o novo dump no diretório /knime/dumps da seguinte forma:

```bash
cd dumps/
rm <dump antigo.sql>
cp ../<dump novo.sql> .
rm ../<dump novo.sql>
```

Para otimizar o redis, configure temporariamente:
```bash
sudo apt install procps
sudo sysctl vm.overcommit_memory=1
```
