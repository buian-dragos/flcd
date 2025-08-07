%{
#include <stdio.h>
#include <stdlib.h>
%}

%token PLUS MINUS MULT DIV ASSIGN LT LE EQ GE GT NE
%token LPAREN RPAREN LBRACE RBRACE LBRACK RBRACK SEMICOLON COMMA
%token DEC RET MAIN PRINT INPUT IF ELSE DEF LOOP VECTOR
%token IDENTIFIER CONSTANT CHAR STRING

%%

program:
    DEF MAIN LPAREN RPAREN LBRACE stmtlist RBRACE
    ;

stmtlist:
    stmt
    | stmt SEMICOLON stmtlist
    ;

stmt:
    declstmt
    | assignstmt
    | iostmt
    | ifstmt
    | loopstmt
    | funcstmt
    | retstmt
    ;

declstmt:
    DEC IDENTIFIER SEMICOLON
    | DEC IDENTIFIER LBRACK RBRACK SEMICOLON
    ;

assignstmt:
    IDENTIFIER ASSIGN expression SEMICOLON
    ;

expression:
    term
    | term PLUS term
    | term MINUS term
    | term MULT term
    | term DIV term
    ;

term:
    factor
    | LPAREN expression RPAREN
    | IDENTIFIER
    | CONSTANT
    ;

factor:
    IDENTIFIER
    | CONSTANT
    | LPAREN expression RPAREN
    ;

iostmt:
    INPUT LPAREN RPAREN SEMICOLON
    | PRINT LPAREN expression RPAREN SEMICOLON
    ;

ifstmt:
    IF LPAREN condition RPAREN LBRACE stmtlist RBRACE
    | IF LPAREN condition RPAREN LBRACE stmtlist RBRACE ELSE LBRACE stmtlist RBRACE
    ;

condition:
    expression relation expression
    ;

relation:
    LT
    | LE
    | EQ
    | GE
    | GT
    | NE
    ;

loopstmt:
    LOOP LPAREN condition RPAREN LBRACE stmtlist RBRACE
    ;

funcstmt:
    DEF IDENTIFIER LPAREN paramlist RPAREN LBRACE stmtlist RBRACE
    ;

paramlist:
    param
    | param COMMA paramlist
    ;

param:
    DEC IDENTIFIER
    ;

retstmt:
    RET expression SEMICOLON
    ;

%%

int main() {
    yyparse();
    return 0;
}

void yyerror(const char *s) {
    fprintf(stderr, "Error: %s\n", s);
}

