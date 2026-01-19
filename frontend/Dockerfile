FROM node:22-alpine

WORKDIR /app/frontend

COPY package*.json ./

RUN npm install

COPY . .

# Build for production or run dev?
# For Docker Compose dev environment, often we just run dev.
# But usually we want to expose host?
CMD ["npm", "run", "dev"]
