from flask import *
from FlaskWrapper import *

fws = FWS()

fws.SetErrorPage("error.html")

Files = fws.LoadFiles("site")

fws.GenerateFuncs(Files)

if __name__ == '__main__':
	fws.app.run(debug=False)
	pass