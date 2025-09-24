FROM node:22-alpine

WORKDIR /app

COPY frontend/package.json ./
RUN npm install && npm audit fix --force

COPY ./frontend .

EXPOSE 3000

CMD ["npm", "run", "dev"]