#!/usr/bin/env python3
"""测试用户输入的JSON"""

from json_fixer import JSONFixer

json_input = '''{"2449":"活动期间，以下商品完成基础任务即可获得流量奖励（搜索流量加权），完成进阶任务即可获得yshopping推奖励金激励。活动详情见：<a href='https://' target='_blank'>2026新品百万对赌计划-商家版</a>","2435":"11月爆品打榜赛第一期（12.1~12.14）期间，以下商品完成基础门槛即可获得yshopping推激励6%，完成进阶门槛10万/20万/30万即可获得yshopping推激励8%/10%/12%（本活动激励，与平台其他营销投入达标返利政策不叠加，因此本活动激励金额，将会从现金营销投入达标返利中扣除）""12440":"12月排位赛第三场（12.1~12.14）期间，以下商品完成基础门槛即可获得yshopping推激励6%，完成进阶门槛10万/20万/30万即可获得yshopping推激励8%/10%/12%（本活动激励，与平台其他营销投入达标返利政策不叠加，因此本活动激励金额，将会从现金营销投入达标返利中扣除）","-1":"活动期间，以下商品完成基础任务即可获得流量奖励（搜索流量加权），完成进阶任务即可获得yshopping推奖励金激励。活动详情见：https://"}'''

print("原始输入:")
print(json_input[:200] + "...")
print()

# 找问题位置
idx = json_input.find('"12440"')
print(f'"12440" 位置: {idx}')

# 看看前后的字符
print(f'位置 {idx-5} 到 {idx+5}: [{json_input[idx-5:idx+5]}]')

# 测试修复
fixer = JSONFixer()
fixed, fixes = fixer.auto_fix(json_input)
print("\n修复操作:", fixes)

is_valid, error = fixer.validate(fixed)
print(f"修复后状态: {'正确' if is_valid else '错误'}")
if error:
    print(f"错误: {error}")
else:
    print("\n修复后JSON:")
    formatted, _ = fixer.format_json(fixed)
    print(formatted)
