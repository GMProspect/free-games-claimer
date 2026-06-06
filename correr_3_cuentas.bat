@echo off
echo Iniciando 3 consolas para reclamar juegos de Epic y Steam...

start "Cuenta 1" cmd /k "set SHOW=1&& set BROWSER_DIR=data\browser1&& echo Iniciando Cuenta 1...&& node epic-games.js && node steam-games.js"
start "Cuenta 2" cmd /k "set SHOW=1&& set BROWSER_DIR=data\browser2&& echo Iniciando Cuenta 2...&& node epic-games.js && node steam-games.js"
start "Cuenta 3" cmd /k "set SHOW=1&& set BROWSER_DIR=data\browser3&& echo Iniciando Cuenta 3...&& node epic-games.js && node steam-games.js"
