       IDENTIFICATION DIVISION.
       PROGRAM-ID. SETTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-STATUS    PIC X(01).
          88 STATUS-OK       VALUE 'Y'.
          88 STATUS-BAD      VALUE 'N'.
       01 WS-CODE      PIC 9(02).
          88 CODE-SEVEN      VALUE 7.
       01 WS-NAME      PIC X(05).
          88 NAME-BOB        VALUE 'BOB'.
       PROCEDURE DIVISION.
           SET STATUS-OK TO TRUE.
           IF STATUS-OK
               DISPLAY 'OK'
           END-IF.
           SET STATUS-BAD TO TRUE.
           IF STATUS-OK
               DISPLAY 'STILL OK'
           ELSE
               DISPLAY 'NOW BAD'
           END-IF.
           SET CODE-SEVEN TO TRUE.
           IF CODE-SEVEN
               DISPLAY 'SEVEN'
           END-IF.
           DISPLAY 'CODE: ' WS-CODE.
           MOVE 'BOB' TO WS-NAME.
           IF NAME-BOB
               DISPLAY 'IS BOB'
           END-IF.
           STOP RUN.