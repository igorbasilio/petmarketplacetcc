import { useState } from "react";
import { Link } from "react-router-dom";
import { buscarServicos } from "../../servicos/catalogo";
import { listarPets } from "../../servicos/pets";
import usarConsulta from "../../hooks/usarConsulta";
import Aviso from "../../componentes/Aviso";
import CabecalhoPagina from "../../componentes/CabecalhoPagina";
import EstadoVazio from "../../componentes/EstadoVazio";
import FiltrosServicos from "../../funcionalidades/busca/FiltrosServicos";
import CartaoServico from "../../funcionalidades/busca/CartaoServico";
import ModalReserva from "../../funcionalidades/agenda/ModalReserva";

export default function BuscarServicos() {
  const [filtros, setFiltros] = useState({});
  const [escolhido, setEscolhido] = useState(null);
  const [mensagem, setMensagem] = useState("");
  const consulta = usarConsulta(buscarServicos, filtros);
  const pets = usarConsulta(listarPets);
  return (
    <>
      <CabecalhoPagina
        titulo="Buscar serviços"
        descricao="Compare preços, avaliações e horários disponíveis."
      />
      <FiltrosServicos aoBuscar={setFiltros} carregando={consulta.carregando} />
      <Aviso
        erro={consulta.erro || pets.erro}
        mensagem={mensagem}
        carregando={consulta.carregando}
      />
      {!pets.carregando &&
        pets.dados?.filter((pet) => pet.ativo).length === 0 && (
          <p>
            Cadastre um pet ativo antes de agendar.{" "}
            <Link className="text-link" to="/tutor/pets">
              Ir para meus pets
            </Link>
          </p>
        )}
      {consulta.dados?.length === 0 && (
        <EstadoVazio
          titulo="Nenhum serviço encontrado"
          texto="Altere os filtros ou tente outro dia."
        />
      )}
      <div className="service-grid">
        {consulta.dados?.map((item) => (
          <CartaoServico
            key={item.id}
            servico={item}
            aoAgendar={setEscolhido}
          />
        ))}
      </div>
      {escolhido && (
        <ModalReserva
          key={escolhido.id}
          servico={escolhido}
          pets={pets.dados || []}
          aoFechar={() => setEscolhido(null)}
          aoConcluir={() => {
            setEscolhido(null);
            setMensagem(
              "Agendamento registrado. Acompanhe a confirmação na sua agenda.",
            );
            consulta.atualizar();
          }}
        />
      )}
    </>
  );
}
