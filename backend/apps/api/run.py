
import os
 
import uvicorn
 
if __name__ == "__main__":
    # Render define PORT; si no existe (uso local), se usa 10000.
    uvicorn.run("app.main:app", host="0.0.0.0", port=int(os.environ.get("PORT", "10000")))
 
