# 1. Base Image: Start with lightweight Node.js
FROM node:18-alpine

# 2. Work Directory
WORKDIR /app

# 3. Dependencies
COPY package.json package-lock.json ./
RUN npm install

# 4. Copy the rest of the code
COPY . .

# 5. Port: Tell Docker this container uses port 3000
EXPOSE 3000

# 6. Command
CMD ["node", "server.js"]