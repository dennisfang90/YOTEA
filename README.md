
# YOTEA Professional v2 食品安全系统

## 运行

```bash
pip3 install -r requirements.txt
python3 -m streamlit run yotea_food_safety_app.py
```

## 功能

- 员工管理：预设 Dennis、Nils
- 多冰箱/冷冻柜/展示柜设备设置
- 温度超限强制填写纠正措施
- 开店/闭店一键检查
- 开封效期管理
- 40×60mm 标签打印 HTML（适配 XP-80T 通过浏览器打印）
- QR 溯源
- 供应商、原料、菜单产品预设
- 产品-原料追溯关联
- 收货检查、清洁消毒、过敏原、虫害、废弃物、培训、偏差、HACCP
- Kommun 检查模式
- CSV 导出

## XP-80T 标签打印说明

系统会生成 40×60mm HTML 标签。点击下载后，用浏览器打开并打印。
打印机纸张设置为 40×60mm 热敏标签纸。云端网页不能直接控制本地 USB 打印机，这是浏览器安全限制。
