from datetime import datetime
import pytz

def fechaActual():
    return datetime.now(pytz.timezone('America/Bogota')).strftime('%Y-%m-%d %H:%M:%S')