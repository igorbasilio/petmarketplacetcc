import api from "../api";
export const listarPets = () => api.get("/pets");
export const salvarPet = (dados, id) =>
  id ? api.put(`/pets/${id}`, dados) : api.post("/pets", dados);
export const removerPet = (id) => api.delete(`/pets/${id}`);
