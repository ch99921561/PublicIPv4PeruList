# PublicIPv4PeruList

Proyecto Python para extraer prefijos IPv4 de ASN peruanos desde DB-IP.

## Estructura

```text
.
|- main.py
|- requirements.txt
|- README.md
|- .gitignore
|- output/
|- templates/
|  |- salida_ipv4.csv
|  |- salida_ipv4.txt
|- public_ipv4_peru_list/
|  |- __init__.py
|  |- config.py
|  |- models.py
|  |- client.py
|  |- parsers.py
|  |- service.py
|  |- exporters.py
```

## Instalacion

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

## Ejecucion

```bash
python main.py
```

Opciones utiles:

```bash
python main.py --sleep 0 --csv peru_ipv4_consolidado.csv --txt peru_ipv4_consolidado.txt --output-dir output
```

## Nota importante

La web publica de DB-IP normalmente muestra solo los primeros 20 prefijos IPv4 por ASN.
Para obtener el listado completo por ASN se requiere API o base de datos licenciada de DB-IP.

## Diagrama de flujo (Mermaid)

```mermaid
flowchart TD
    A[Iniciar main.py] --> B[Descargar pagina pais PE]
    B --> C[Extraer enlaces ASN]
    C --> D[Iterar ASN]
    D --> E[Descargar pagina ASN]
    E --> F[Extraer tabla IPv4 Network]
    F --> G[Consolidar y deduplicar]
    G --> H[Guardar CSV y TXT en output]
    H --> I[Fin]
```
