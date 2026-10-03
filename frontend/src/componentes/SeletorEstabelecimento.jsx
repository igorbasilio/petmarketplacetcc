import { usarEstabelecimento } from "../contexto/ContextoEstabelecimento";

export default function SeletorEstabelecimento() {
  const { estabelecimentos, selecionado, selecionar } = usarEstabelecimento();
  if (!estabelecimentos.length)
    return <p>Cadastre um estabelecimento para começar.</p>;
  return (
    <label className="selector-establishment">
      Estabelecimento
      <select
        value={selecionado?.id || ""}
        onChange={(evento) => selecionar(evento.target.value)}
      >
        {estabelecimentos.map((item) => (
          <option key={item.id} value={item.id}>
            {item.nome_fantasia}
            {item.ativo ? "" : " (inativo)"}
          </option>
        ))}
      </select>
    </label>
  );
}
