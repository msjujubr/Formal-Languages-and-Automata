#ifndef FUNCIONES_H
#define FUNCIONES_H

#include "automata.h"

int testar_palavra(const Automato *af, const char *palavra);
Automato convert_AFN_AFNlambida(const Automato *af);
Automato convert_AFNlambda_AFN(const Automato *af);
Automato convert_AFN_AFD(const Automato *af);
Automato minimize_AFD(const Automato *af);

Automato uniao_AF(const Automato *af1, const Automato *af2);
Automato interseccao_AF(const Automato *af1, const Automato *af2);
Automato subtracao_AF(const Automato *af1, const Automato *af2);
Automato complemento_AF(const Automato *af);

#endif