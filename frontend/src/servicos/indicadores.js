import api from "../api";
export const consultarIndicadores = (params) =>
  api.get("/indicadores", { params });
