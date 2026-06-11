# 天气查询技能

## 触发条件
- 用户问天气时自动使用
- 每天早上8点定时推送时使用

## 查询方式
使用 web_fetch 工具调用和风天气 API（免费版）：

实时天气：https://devapi.qweather.com/v7/weather/now?location=CITY_ID&key=QWEATHER_API_KEY
7天预报：https://devapi.qweather.com/v7/weather/7d?location=CITY_ID&key=QWEATHER_API_KEY
空气质量：https://devapi.qweather.com/v7/air/now?location=CITY_ID&key=QWEATHER_API_KEY

## 配置参数
- QWEATHER_API_KEY = 在此填入你的和风天气API密钥
- QWEATHER_CITY_ID = 101210101  (杭州市，改成你的城市)

## 城市ID对照
- 杭州 101210101
- 北京 101010100
- 上海 101020100
- 广州 101280101
- 深圳 101280601
完整城市列表: https://github.com/qwd/LocationList/blob/master/China-City-List-latest.csv

## 输出格式
☀️ 今日天气 {日期}
📍 {城市名}
🌡️ 温度：{当前温度}℃（体感 {体感温度}℃）
💧 湿度：{湿度}%
🌬️ {风向} {风力等级}级
🌫️ 空气质量：{AQI数值} {空气质量等级}
📋 穿衣建议：{根据温度智能生成}

## 7天预报格式
{日期} {天气图标} {白天天气} {最低温}~{最高温}℃
