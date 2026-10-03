export default function Campo({
  rotulo,
  valor,
  aoAlterar,
  tipo = "text",
  className = "",
  ...propriedades
}) {
  return (
    <label className={className}>
      {rotulo}
      <input
        type={tipo}
        value={valor ?? ""}
        onChange={(evento) => aoAlterar(evento.target.value)}
        {...propriedades}
      />
    </label>
  );
}
