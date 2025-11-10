import pandas as pd
import time
import json
from  datetime import datetime
import sys
sys.path.insert(0,r'..')
from table_reader import transfer_data
from dataclasses import dataclass


# ===== 1. config =====
EXCEL_FILE = r'D:\workspace\data_sender\DATAS\4号球6月-7月数据.xlsx'
SHEET = 3
TAG_COLS = None
FIELD_COLS = None
TIME_COL = [1]
BATCH_SIZE = 100
POST_URL = 'http://localhost:8080/telegraf'
INTERVAL_SEC = 1

# ===== 2.&3. read and clean =====
df = transfer_data(EXCEL_FILE,errors='coerce',parse_dates=TIME_COL,sheet_name=SHEET)
# print(df.columns)
class df_Something:
    measurement: str = None
    mapping: dict
    tag_set2 = ['monitored','set']
    df: pd.DataFrame
    @classmethod
    def get_data_structured(cls,column):
        return cls.mapping[column]
    
    @classmethod
    def gen_row_to_json(cls,column):
        (obj, status), field = cls.get_data_structured(column)
        for value in df[column]:
            yield {'measurement':cls.measurement,
                    'tags':{
                        'obj':obj,
                        'status':status
                    },
                    'fields':{
                        field:value
                    },
                    'timestamp': int(time.time()*1e9)
                }

class df_OresFeed(df_Something):
    df = df[['datetime','给矿量设定值','给矿量检测值','给矿水量实时测量值','给矿压力','给矿体积流量','给矿浓度']]
    measurement = 'OresFeed'
    tag_set1 = ['ores','h20']
    # tag_set2 = ['set','monitored']
    field_keys = ['quantity','pressure','flow_rate','concentration']
                # data_model: ([tag1:type,tag2:obj],field_key)
    mapping = {
            '给矿量设定值':([tag_set1[0],df_Something.tag_set2[1]],field_keys[0]),
            '给矿量检测值':([tag_set1[0],df_Something.tag_set2[0]],field_keys[0]),
            '给矿水量实时测量值':([tag_set1[1],df_Something.tag_set2[0]],field_keys[0]),
            '给矿压力':([tag_set1[0],df_Something.tag_set2[0]],field_keys[1]),
            '给矿体积流量':([tag_set1[0],df_Something.tag_set2[0]],field_keys[2]),
            '给矿浓度':([tag_set1[0],df_Something.tag_set2[0]],field_keys[3])
        }

    
class df_Pool(df_Something):
    df = df[['datetime','泵池补加水检测值','泵池液位检测值']]
    measurement = 'Pool'
    tag_set1 = ['h2o_added','level']
    # tag2 = 'monitored'
    field_keys = ['quantity','height']
    mapping = {
            '泵池补加水检测值':([tag_set1[0],df_Something.tag_set2[0]],field_keys[0]),
            '泵池液位检测值':([tag_set1[1],df_Something.tag_set2[0]],field_keys[1])
        }

    
class df_Mill(df_Something):
    df = df[['datetime','磨机功率','球磨磨矿浓度','磨机磨音']]
    measurement = 'Mill'
    tag_set1 = ['mill','ores']
    # tag2 = 'monitored'
    field_keys = ['power','concentration','sound']
    mapping = {
        '磨机功率':([tag_set1[0],df_Something.tag_set2[0]],field_keys[0]),
        '球磨磨矿浓度':([tag_set1[1],df_Something.tag_set2[0]],field_keys[1]),
        '磨机磨音':([tag_set1[0],df_Something.tag_set2[0]],field_keys[2])
    }

class df_Overflow(df_Something):
    df = df[['datetime','溢流浓度','溢流200目粒度','溢流流量','溢流80目粒度']]
    measurement = 'Overflow'
    tag_set1 = ['Overflow','200mu','80mu']
    # tag2 = 'monitored'
    field_keys = ['concentration','granularity','flow_rate']
    mapping = {
        '溢流浓度':([tag_set1[0],df_Something.tag_set2[0]],field_keys[0]),
        '溢流200目粒度':([tag_set1[1],df_Something.tag_set2[0]],field_keys[1]),
        '溢流流量':([tag_set1[0],df_Something.tag_set2[0]],field_keys[2]),
        '溢流80目粒度':([tag_set1[2],df_Something.tag_set2[0]],field_keys[1])
    }

class df_SlurryPump(df_Something):
    df = df[['datetime','渣浆泵频率检测值','渣浆泵电流检测值','渣浆泵功率','渣浆泵频率设定值']]
    measurement = 'SlurryPump'
    tag1 = 'SlurryPump'
    # tag_set2 = ['mon']
    field_keys = ['frequency','current','power']
    mapping = {
        '渣浆泵频率检测值':([tag1,df_Something.tag_set2[0]],field_keys[0]),
        '渣浆泵电流检测值':([tag1,df_Something.tag_set2[0]],field_keys[1]),
        '渣浆泵功率':([tag1,df_Something.tag_set2[0]],field_keys[2]),
        '渣浆泵频率设定值':([tag1,df_Something.tag_set2[1]],field_keys[0])
    }

class df_Cyclone(df_Something):
    df = df[['datetime','旋流器沉砂浓度','旋流器沉砂干矿量','返砂水量']]
    measurement = 'Cyclone'
    tag_set1 = ['grid','dry_ore','return_grid_h2o']
    field_keys = ['concentration','quantity']
    mapping = {
        '旋流器沉砂浓度':([tag_set1[0],df_Something.tag_set2[0]],field_keys[0]),
        '旋流器沉砂干矿量':([tag_set1[1],df_Something.tag_set2[0]],field_keys[1]),
        '返砂水量':([tag_set1[2],df_Something.tag_set2[0]],field_keys[1])
    }

class df_ConveyorBelt(df_Something):
    df = df[['datetime','给矿皮带频率实时测量值']]
    measurement = 'ConveyorBelt'
    tag1 = 'convyor_belt'
    field = 'frequency'
    mapping = {
        '给矿皮带频率实时测量值': ([tag1,df_Something.tag_set2[0]],field)
    }

# ===== 4. pack datas ======
# 该方法我们写到了所有变量类型的父类`df_Something`里

# ===== 5. send package =====
# 见 multiproc_test.py
