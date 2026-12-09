"""Инициализация пакета конфигурации и подключение PyMySQL как MySQLdb."""

import pymysql

# Патчим версию драйвера для совместимости с проверкой Django 5.1+
pymysql.version_info = (2, 2, 1, "final", 0)
pymysql.install_as_MySQLdb()
