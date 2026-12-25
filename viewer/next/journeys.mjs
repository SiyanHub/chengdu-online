// Six short walks and drives. Poses are in metres in the project frame.
// Only site-specific events inside a short radius can earn a stamp.
export const journeys=[
 {id:'drive',mark:'行',title:'玉林兜风',place:'玉林东路',icon:'car',hour:'day',
 pose:[-588.754,-3097.705,38.37,-12,.1,68],hint:'上车出发',desc:'开到橙色车位并停稳',range:8},
 {id:'tea',mark:'茗',title:'慢饮盖碗',place:'东城根上街',icon:'tea',hour:'gold',
 pose:[-510.3,390.51,279,-20,.16,66],hint:'在茶桌边坐下',desc:'喝一口盖碗茶',range:11},
 {id:'hoop',mark:'跃',title:'街头三分',place:'校中路',icon:'ball',hour:'day',
 pose:[250,-1783.16,90,12,.04,66],hint:'投进一个三分球',desc:'指针到绿色区域就出手',range:16},
 {id:'lamp',mark:'灯',title:'点灯时分',place:'总府路',icon:'bulb',hour:'night',
 pose:[1440.51,-56.66,74,-9,-.35,66],hint:'关掉身边的路灯',desc:'再把这一盏点亮',range:8},
 {id:'bench',mark:'歇',title:'歇一哈',place:'春熙路',icon:'bench',hour:'gold',
 pose:[1377.2,-238.2,300,-17,.04,66],hint:'找个位置坐下',desc:'在候车亭歇一会儿',range:9},
 {id:'photo',mark:'影',title:'锦江夜色',place:'安顺廊桥',icon:'photo',hour:'night',
 focus:[1926.35,-1732.16,6.5],pose:[1984.445,-1711.188,253.9,7,.26,66],hint:'拍下安顺廊桥',desc:'让桥拱落在取景框中',range:28}
]
