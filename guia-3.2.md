# Guia da versão 3.2 {#guia-nimbo-32}

## Renovar uma chave de API {#renovacao-32}

### Página 7 {#guia-32-p7}

Abra **Configurações → Chaves de API**, selecione a chave e escolha **Criar substituta**.

### Página 8 {#guia-32-p8}

Atualize a integração para usar a nova chave e confirme que ela funciona antes de revogar a anterior.


## Verificar uma integração {#integracao-32}

### Página 9 {#guia-32-p9}

Abra **Painel de integrações**, selecione o conector e execute **Testar conexão**. O estado **Operacional** confirma que a Nimbo recebeu uma resposta do conector.

## Consultar eventos de credenciais {#auditoria-32}

### Página 12 {#guia-32-p12}

Abra **Auditoria → Eventos**. Use o filtro **Credencial** para localizar registros de criação ou revogação. Cada evento informa a data e o ambiente.

## Prazo de retenção dos eventos {#retencao-32}

### Página 13 {#guia-32-p13}

A Nimbo mantém os eventos de auditoria por **30 dias** na versão 3.2. A contagem começa na data do evento.

## Exportar eventos de auditoria {#exportacao-32}

### Página 14 {#guia-32-p14}

Em **Auditoria → Eventos**, aplique o intervalo de datas e selecione **Exportar CSV**. A opção está disponível para perfis autorizados a exportar eventos.
