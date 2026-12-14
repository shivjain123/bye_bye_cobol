       IDENTIFICATION DIVISION.
       PROGRAM-ID. COPY1.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       COPY TESTCP2.
       COPY NOSUCH01.
       COPY DFHAID.
       PROCEDURE DIVISION.
       MAIN-PARA.
           MOVE 'WIDGET' TO CP-NAME.
           MOVE 42 TO CP-QTY.
           SET CP-ON TO TRUE.
           ADD CP-QTY TO CP-TOTAL.
           DISPLAY "NAME=[" CP-NAME "] QTY=[" CP-QTY "] TOTAL=[" CP-TOTAL "]".
           IF CP-ON
               DISPLAY "FLAG ON"
           END-IF.
           IF EIBAID = DFHENTER
               DISPLAY "WRONG"
           ELSE
               DISPLAY "NOT ENTER"
           END-IF.
           STOP RUN.