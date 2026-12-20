'''
# Copyright (c) [2025] [01Studio]. Licensed under the MIT License.
实验名称：获取某个城市天气信息
作者：01Studio
说明：通过Socket通讯从01Studio天气服务器获取深圳的天气信息。
      不同城市编码可参考 “天气城市码202112.txt”
'''

#导入相关模块
import network, usocket, time, machine, json
from machine import Pin,Timer

#WIFI连接函数
def WIFI_Connect():
    
    global mac_str

    WIFI_LED=Pin(2, Pin.OUT) #初始化WIFI指示灯

    wlan = network.WLAN(network.STA_IF) #STA模式
    wlan.active(True)                   #激活接口
    start_time=time.time()              #记录时间做超时判断
    
    if not wlan.isconnected():
        print('Connecting to network...')
        wlan.connect('01Studio', '88888888') #输入WIFI账号密码

        while not wlan.isconnected():

            #LED闪烁提示
            WIFI_LED.value(1)
            time.sleep_ms(300)
            WIFI_LED.value(0)
            time.sleep_ms(300)

            #超时判断,15秒没连接成功判定为超时
            if time.time()-start_time > 15 :
                print('WIFI Connected Timeout!')
                wlan.active(False) #反激活WiFi
                break

    if wlan.isconnected(): #连接成功
        
        #LED点亮
        WIFI_LED.value(1)

        #串口打印网络IP等信息
        print('network information:', wlan.ifconfig())
        
        return True

    else:
        return False

#获取天气信息
def weather_get():
    
    #获取Chip_ID(即MAC地址)，并转换为十六进制字符串格式
    chip_id_str = ':'.join([f"{b:02x}" for b in machine.unique_id()])
    print('chip id: ', chip_id_str)
    
    #要发送给服务器数据
    send_info = {
        'city':'深圳',    
        'citycode': '101280601',
        'product':'pyClock',
        'chip_id':chip_id_str,
        'version':'2.5.0'
        }    

    send_info_str = json.dumps(send_info) #转成json字符串
    
    
    try:
        # 创建socket对象
        s=usocket.socket()
        
        #域名解析
        addr_info = usocket.getaddrinfo('weather.01studio.cc', 10241) 
        addr = addr_info[0][-1]
        
        #连接服务器
        s.connect(addr)

        # 设置接收超时时间为30秒
        s.settimeout(20.0)
        
        # 发送数据
        s.send(send_info_str)

        data = s.recv(256)
        print('收到响应:', data.decode('utf-8'))
        
        
        #json转成数组
        rev_data = json.loads(data.decode('utf-8'))       
        
        weather = [
                    rev_data['当日天气'],
                    rev_data['当日最低温'],
                    rev_data['当日最高温'],
                    rev_data['实时天气'],
                    rev_data['实时空气质量'],
                    rev_data['实时风向'],
                    rev_data['实时风力级数'],
                    rev_data['实时温度'],
                    rev_data['实时湿度'],
                ]
                   
        print('当日天气:',weather[0])
        print('当日最低温:',weather[1])
        print('当日最高温:',weather[2])
        print('实时天气:',weather[3])
        print('实时空气质量:',weather[4])
        print('实时风向:',weather[5])
        print('实时风力级数:',weather[6])
        print('实时温度:',weather[7])
        print('实时湿度:',weather[8])
        
        # 关闭socket连接
        s.close()

    except Exception as e:
        print('error:', e)
        try:
            s.close()
        except:
            pass

if WIFI_Connect(): #WiFi连接成功
    
    weather_get() #获取天气信息