from PIL import Image
im=Image.open('/mnt/c/Users/wang/AppData/Local/Temp/opencode/kodi-icon.png')
print('kodi', im.size, im.mode)
im2=Image.open('/mnt/c/Users/wang/AppData/Local/Temp/opencode/our-icon.png')
print('ours', im2.size, im2.mode)
