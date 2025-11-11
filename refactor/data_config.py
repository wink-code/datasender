"""
Data configuration: measurement definitions and field mappings.
This replaces the repetitive df_Something class hierarchy.
"""

MEASUREMENTS = {
    'OresFeed': {
        'columns': ['datetime', '给矿量设定值', '给矿量检测值', '给矿水量实时测量值', '给矿压力', '给矿体积流量', '给矿浓度'],
        'fields': {
            '给矿量设定值': {'tags': {'obj': 'ores', 'status': 'set'}, 'field_name': 'quantity'},
            '给矿量检测值': {'tags': {'obj': 'ores', 'status': 'monitored'}, 'field_name': 'quantity'},
            '给矿水量实时测量值': {'tags': {'obj': 'h20', 'status': 'monitored'}, 'field_name': 'quantity'},
            '给矿压力': {'tags': {'obj': 'ores', 'status': 'monitored'}, 'field_name': 'pressure'},
            '给矿体积流量': {'tags': {'obj': 'ores', 'status': 'monitored'}, 'field_name': 'flow_rate'},
            '给矿浓度': {'tags': {'obj': 'ores', 'status': 'monitored'}, 'field_name': 'concentration'},
        }
    },
    'Pool': {
        'columns': ['datetime', '泵池补加水检测值', '泵池液位检测值'],
        'fields': {
            '泵池补加水检测值': {'tags': {'obj': 'h2o_added', 'status': 'monitored'}, 'field_name': 'quantity'},
            '泵池液位检测值': {'tags': {'obj': 'level', 'status': 'monitored'}, 'field_name': 'height'},
        }
    },
    'Mill': {
        'columns': ['datetime', '磨机功率', '球磨磨矿浓度', '磨机磨音'],
        'fields': {
            '磨机功率': {'tags': {'obj': 'mill', 'status': 'monitored'}, 'field_name': 'power'},
            '球磨磨矿浓度': {'tags': {'obj': 'ores', 'status': 'monitored'}, 'field_name': 'concentration'},
            '磨机磨音': {'tags': {'obj': 'mill', 'status': 'monitored'}, 'field_name': 'sound'},
        }
    },
    'Overflow': {
        'columns': ['datetime', '溢流浓度', '溢流200目粒度', '溢流流量', '溢流80目粒度'],
        'fields': {
            '溢流浓度': {'tags': {'obj': 'Overflow', 'status': 'monitored'}, 'field_name': 'concentration'},
            '溢流200目粒度': {'tags': {'obj': '200mu', 'status': 'monitored'}, 'field_name': 'granularity'},
            '溢流流量': {'tags': {'obj': 'Overflow', 'status': 'monitored'}, 'field_name': 'flow_rate'},
            '溢流80目粒度': {'tags': {'obj': '80mu', 'status': 'monitored'}, 'field_name': 'granularity'},
        }
    },
    'SlurryPump': {
        'columns': ['datetime', '渣浆泵频率检测值', '渣浆泵电流检测值', '渣浆泵功率', '渣浆泵频率设定值'],
        'fields': {
            '渣浆泵频率检测值': {'tags': {'obj': 'SlurryPump', 'status': 'monitored'}, 'field_name': 'frequency'},
            '渣浆泵电流检测值': {'tags': {'obj': 'SlurryPump', 'status': 'monitored'}, 'field_name': 'current'},
            '渣浆泵功率': {'tags': {'obj': 'SlurryPump', 'status': 'monitored'}, 'field_name': 'power'},
            '渣浆泵频率设定值': {'tags': {'obj': 'SlurryPump', 'status': 'set'}, 'field_name': 'frequency'},
        }
    },
    'Cyclone': {
        'columns': ['datetime', '旋流器沉砂浓度', '旋流器沉砂干矿量', '返砂水量'],
        'fields': {
            '旋流器沉砂浓度': {'tags': {'obj': 'grid', 'status': 'monitored'}, 'field_name': 'concentration'},
            '旋流器沉砂干矿量': {'tags': {'obj': 'dry_ore', 'status': 'monitored'}, 'field_name': 'quantity'},
            '返砂水量': {'tags': {'obj': 'return_grid_h2o', 'status': 'monitored'}, 'field_name': 'quantity'},
        }
    },
    'ConveyorBelt': {
        'columns': ['datetime', '给矿皮带频率实时测量值'],
        'fields': {
            '给矿皮带频率实时测量值': {'tags': {'obj': 'convyor_belt', 'status': 'monitored'}, 'field_name': 'frequency'},
        }
    },
}
