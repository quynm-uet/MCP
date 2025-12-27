DSL_VERSION = 3

import katalka.dsl.azure.Application
import katalka.dsl.azure.TlsCertificateCertManager
import katalka.dsl.azure.SharedEmptyDirVolume

specStorage << [
    subscription: 'toloka-prod',
    kubernetes_context: 'prod-tlk-cluster',
    namespace: 'production-external-mock-mcp',
    registry: 'tlkprodregistry.azurecr.io',
    base_host: 'external-mock-mcp.toloka.cloud',
    secret_prefix: 'prod-tlk',
    dns_zone: 'toloka.network',
    elastic_host: 'elastic.infra-tlk-cluster.infra-tlk.toloka.network:9200'
]

setupNamespace {
    name = specStorage['namespace']
    subscription = specStorage['subscription']
    kubernetesContext = specStorage['kubernetes_context']

    enableServiceMesh = true

    addApplication 'external-mock-mcp', {
        setupDeployment {
            replicas = 1
        }

        setupNetwork {
            dnsZone = specStorage['dns_zone']
        }

        addContainer 'ms', {
            image = "${specStorage['registry']}/toloka-external-mock-mcp"
            tag = 'main-+'

            cpu = 0.2
            ram = '500Mi'
            cpu_no_limit = true

            addRoute("${specStorage['base_host']}-api-external-mock-mcp", {
                host = specStorage['base_host']
                addPaths('/sse', '/messages', '/api/v0', '/api/admin', '/mcp')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addVolume(SharedEmptyDirVolume, '/var/log/tqms') {

                name = 'var-log'
                size = '1Gi'
            }

            addSecret 'JWT_SECRET_KEY', {
                name = "${specStorage['secret_prefix']}-external-mock-mcp-jwt-secret"
            }
        }
    }

    addApplication 'internal-manufacturing-mock-tool', {
        setupDeployment {
            replicas = 2
        }

        setupNetwork {
            dnsZone = specStorage['dns_zone']
        }

        addContainer 'ms', {
            image = "${specStorage['registry']}/internal-manufacturing-mock-tool"
            tag = 'main-+'

            cpu = 0.2
            ram = '500Mi'
            cpu_no_limit = true

            addRoute("${specStorage['base_host']}-api-internal-manufacturing-mock-tool", {
                host = specStorage['base_host']
                addPaths('/im/part1', '/im/part2')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addVolume(SharedEmptyDirVolume, '/var/log/tqms') {

                name = 'var-log'
                size = '1Gi'
            }

            addSecret 'JWT_SECRET_KEY', {
                name = "${specStorage['secret_prefix']}-external-mock-mcp-jwt-secret"
            }
        }
    }

    addApplication 'external-retail-mock-tool', {
        setupDeployment {
            replicas = 2
        }

        setupNetwork {
            dnsZone = specStorage['dns_zone']
        }

        addContainer 'ms', {
            image = "${specStorage['registry']}/external-retail-mock-tool"
            tag = 'main-+'

            cpu = 0.2
            ram = '500Mi'
            cpu_no_limit = true

            addRoute("${specStorage['base_host']}-api-external-retail-mock-tool", {
                host = specStorage['base_host']
                addPaths('/er/mcp')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addVolume(SharedEmptyDirVolume, '/var/log/tqms') {

                name = 'var-log'
                size = '1Gi'
            }

            addSecret 'JWT_SECRET_KEY', {
                name = "${specStorage['secret_prefix']}-external-mock-mcp-jwt-secret"
            }
        }
    }

    addApplication 'internal-retail-mock-tool', {
        setupDeployment {
            replicas = 2
        }

        setupNetwork {
            dnsZone = specStorage['dns_zone']
        }

        addContainer 'ms', {
            image = "${specStorage['registry']}/internal-retail-mock-tool"
            tag = 'main-+'

            cpu = 0.2
            ram = '500Mi'
            cpu_no_limit = true

            addRoute("${specStorage['base_host']}-api-internal-retail-mock-tool", {
                host = specStorage['base_host']
                addPaths('/ir/part1', '/ir/part2')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addVolume(SharedEmptyDirVolume, '/var/log/tqms') {

                name = 'var-log'
                size = '1Gi'
            }

            addSecret 'JWT_SECRET_KEY', {
                name = "${specStorage['secret_prefix']}-external-mock-mcp-jwt-secret"
            }
        }
    }

    addApplication 'internal-healthcare-mock-tool', {
        setupDeployment {
            replicas = 2
        }

        setupNetwork {
            dnsZone = specStorage['dns_zone']
        }

        addContainer 'ms', {
            image = "${specStorage['registry']}/internal-healthcare-mock-tool"
            tag = 'main-+'

            cpu = 0.2
            ram = '500Mi'
            cpu_no_limit = true

            addRoute("${specStorage['base_host']}-api-internal-healthcare-mock-tool", {
                host = specStorage['base_host']
                addPaths('/ih/mcp')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addVolume(SharedEmptyDirVolume, '/var/log/tqms') {

                name = 'var-log'
                size = '1Gi'
            }

            addSecret 'JWT_SECRET_KEY', {
                name = "${specStorage['secret_prefix']}-external-mock-mcp-jwt-secret"
            }
        }
    }

    addApplication 'external-teleco-mock-tool', {

        setupDeployment  {
            replicas = 2
        }

        setupNetwork {
            dnsZone = specStorage['dns_zone']
        }

        addContainer 'ms', {
            image = "${specStorage['registry']}/external-teleco-mock-tool"
            tag = 'main-+'

            cpu = 0.2
            ram = '500Mi'
            cpu_no_limit = true

            addRoute("${specStorage['base_host']}-api-external-teleco-mock-tool", {
                host = specStorage['base_host']
                addPaths('/et/mcp-all', '/et/mcp1', '/et/mcp2')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addVolume(SharedEmptyDirVolume, '/var/log/tqms') {

                name = 'var-log'
                size = '1Gi'
            }

            addSecret 'JWT_SECRET_KEY', {
                name = "${specStorage['secret_prefix']}-external-mock-mcp-jwt-secret"
            }
        }
    }

    addApplication 'external-healthcare2-mock-tool', {

        setupDeployment  {
            replicas = 2
        }

        setupNetwork {
            dnsZone = specStorage['dns_zone']
        }

        addContainer 'ms', {
            image = "${specStorage['registry']}/external-healthcare-2-mock-tool"
            tag = 'main-+'

            cpu = 0.2
            ram = '500Mi'
            cpu_no_limit = true

            addRoute("${specStorage['base_host']}-api-external-healthcare2-mock-tool", {
                host = specStorage['base_host']
                addPaths('/eh2/mcp-all', '/eh2/mcp1', '/eh2/mcp2')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addVolume(SharedEmptyDirVolume, '/var/log/tqms') {

                name = 'var-log'
                size = '1Gi'
            }

            addSecret 'JWT_SECRET_KEY', {
                name = "${specStorage['secret_prefix']}-external-mock-mcp-jwt-secret"
            }
        }
    }


    addApplication 'internal-telecom-one-mock-tool', {

        setupDeployment  {
            replicas = 2
        }

        setupNetwork {
            dnsZone = specStorage['dns_zone']
        }

        addContainer 'ms', {
            image = "${specStorage['registry']}/internal-telecom-one-mock-tool"
            tag = 'main-+'

            cpu = 0.2
            ram = '500Mi'
            cpu_no_limit = true

            addRoute("${specStorage['base_host']}-api-internal-telecom-one-mock-tool", {
                host = specStorage['base_host']
                addPaths('/it-1/part1', '/it-1/part2')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addVolume(SharedEmptyDirVolume, '/var/log/tqms') {

                name = 'var-log'
                size = '1Gi'
            }

            addSecret 'JWT_SECRET_KEY', {
                name = "${specStorage['secret_prefix']}-external-mock-mcp-jwt-secret"
            }
        }
    }

    addApplication 'internal-telecom-two-mock-tool', {

        setupDeployment  {
            replicas = 2
        }

        setupNetwork {
            dnsZone = specStorage['dns_zone']
        }

        addContainer 'ms', {
            image = "${specStorage['registry']}/internal-telecom-two-mock-tool"
            tag = 'main-+'

            cpu = 0.2
            ram = '500Mi'
            cpu_no_limit = true

            addRoute("${specStorage['base_host']}-api-internal-telecom-two-mock-tool", {
                host = specStorage['base_host']
                addPaths('/it-2/part1', '/it-2/part2')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addVolume(SharedEmptyDirVolume, '/var/log/tqms') {

                name = 'var-log'
                size = '1Gi'
            }

            addSecret 'JWT_SECRET_KEY', {
                name = "${specStorage['secret_prefix']}-external-mock-mcp-jwt-secret"
            }
        }
    }

    addApplication 'external-healthcare-mock-tool', {

        setupDeployment  {
            replicas = 2
        }

        setupNetwork {
            dnsZone = specStorage['dns_zone']
        }

        addContainer 'ms', {
            image = "${specStorage['registry']}/external-healthcare-mock-tool"
            tag = 'main-+'

            cpu = 0.2
            ram = '500Mi'
            cpu_no_limit = true

            addRoute("${specStorage['base_host']}-api-external-healthcare-mock-tool", {
                host = specStorage['base_host']
                addPaths('/external-healthcare/mcp1', '/external-healthcare/mcp2')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addVolume(SharedEmptyDirVolume, '/var/log/tqms') {

                name = 'var-log'
                size = '1Gi'
            }

            addSecret 'JWT_SECRET_KEY', {
                name = "${specStorage['secret_prefix']}-external-mock-mcp-jwt-secret"
            }
        }
    }

    addApplication 'external-manufacturing-mock-tool', {

        setupDeployment  {
            replicas = 2
        }

        setupNetwork {
            dnsZone = specStorage['dns_zone']
        }

        addContainer 'ms', {
            image = "${specStorage['registry']}/external-manufacturing-mock-tool"
            tag = 'main-+'

            cpu = 0.2
            ram = '500Mi'
            cpu_no_limit = true

            addRoute("${specStorage['base_host']}-api-external-manufacturing-mock-tool", {
                host = specStorage['base_host']
                addPaths('/external-manufacturing/mcp1', '/external-manufacturing/mcp2')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addVolume(SharedEmptyDirVolume, '/var/log/tqms') {

                name = 'var-log'
                size = '1Gi'
            }

            addSecret 'JWT_SECRET_KEY', {
                name = "${specStorage['secret_prefix']}-external-mock-mcp-jwt-secret"
            }
        }
    }

    addApplication 'external-retail-test-mock-tool', {

        setupDeployment  {
            replicas = 1
        }

        setupNetwork {
            dnsZone = specStorage['dns_zone']
        }

        addContainer 'ms', {
            image = "${specStorage['registry']}/external-retail-server-mock-tool"
            tag = 'main-+'

            cpu = 0.2
            ram = '500Mi'
            cpu_no_limit = true

            addEnv([
                USE_MLHUB_DATA_PATCH_GENERATOR: '0'
            ])

            addRoute("${specStorage['base_host']}-api-external-retail-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/external-retail-v2/mcp')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-external-retail-test-mock-tool-sandbox", {
                host = specStorage['base_host']
                addPaths('/external-retail-v2/sandbox')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addVolume(SharedEmptyDirVolume, '/var/log/tqms') {

                name = 'var-log'
                size = '1Gi'
            }

            addSecret 'JWT_SECRET_KEY', {
                name = "${specStorage['secret_prefix']}-external-mock-mcp-jwt-secret"
            }
            addSecret 'ANTHROPIC_API_KEY', {
                name = "${specStorage['secret_prefix']}-external-mock-mcp-anthropic-api-key"
            }
            addSecret 'MLHUB_JWT_SECRET_KEY', {
                name = "${specStorage['secret_prefix']}-datagents-mlhub-jwt-secret"
            }
        }
    }
    // LKOZ: target server for copilot project
    addApplication 'external-retail-v3-test-mock-tool', {

        setupDeployment  {
            replicas = 1
        }

        setupNetwork {
            dnsZone = specStorage['dns_zone']
        }

        setupInitContainers(
            newInitContainer {
                name = "mkdir"
                image = "${specStorage['registry']}/dockerio/library/busybox"
                tag = '1.28'
                ram = '128Mi'
                cpu = 0.5
                command = ["sh"]
                args = ["-c", "mkdir -p /var/log/tlk/ && chown -R 1000:1000 /var/log/tlk/"]
                addVolume(SharedEmptyDirVolume, '/var/log/') {
                    name = 'var-log'
                    size = '1Gi'
                }
            }
        )

        addContainer 'ms', {
            image = "${specStorage['registry']}/external-retail-server-v3-mock-tool"
            tag = 'main-+'

            cpu = 0.5
            ram = '1Gi'
            cpu_no_limit = true

            addEnv([
                USE_MLHUB_DATA_PATCH_GENERATOR: '0',
                SERVER_BASE_HOST: "https://${specStorage['base_host']}",
                LOG_ALL_LOGS_APPENDER: 'ASYNC_FILE__toloka',
                LOG_ERR_LOGS_APPENDER: 'ASYNC_FILE__errors',
                LOG_DIR: '/var/log/tlk',
                SPRING_APPLICATION_NAME: 'external-retail-v3-test-mock-tool'
            ])

            addRoute("${specStorage['base_host']}-api-external-retail-v3-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/external-retail-v3')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-internal-retail-v1-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/internal-retail-v1')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-consulting-v1-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/consulting-v1')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-sandbox-auto-insurance-v1-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/sandbox-auto-insurance-v1')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-sandbox-food-store-v1-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/sandbox-food-store-v1')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-sandbox-neobank-support-v1-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/sandbox-neobank-support-v1')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-sandbox-telecom-support-v1-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/sandbox-telecom-support-v1')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-external-booking-v1-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/external-booking-v1')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-orch-consulting-v1-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/orch-consulting-v1')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-orch-corporate-bank-v1-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/orch-corporate-bank-v1')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-mcp-servers-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/mcp-servers')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-agentic-rlgym-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/v1/agentic-rlgym')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addVolume(SharedEmptyDirVolume, '/var/log') {
                name = 'var-log'
                size = '1Gi'
            }

            addSecret 'JWT_SECRET_KEY', {
                name = "${specStorage['secret_prefix']}-external-mock-mcp-jwt-secret"
            }
            addSecret 'ANTHROPIC_API_KEY', {
                name = "${specStorage['secret_prefix']}-external-mock-mcp-anthropic-api-key"
            }
            addSecret 'MLHUB_JWT_SECRET_KEY', {
                name = "${specStorage['secret_prefix']}-datagents-mlhub-jwt-secret"
            }
            addSecret 'POSTGRES_CONNECTION_STRING', {
                name = "${specStorage['secret_prefix']}-external-mock-mcp-postgres-connection"  // PostgreSQL connection string for persistent storage
            }

        }

        addContainer 'filebeat', {
            cpu = 0.1
            ram = '200Mi'
            image = "${specStorage['registry']}/filebeat/filebeat-tlk"
            tag = '0.6'

            addEnv([
                ELASTICSEARCH_HOST: specStorage['elastic_host'],
            ])

            addSecret 'ELASTICSEARCH_PASSWORD', {
                name = "${specStorage['secret_prefix']}-elastic-password"
            }

            addVolume(SharedEmptyDirVolume, '/var/log') {
                name = 'var-log'
                size = '1Gi'
            }

        }
    }
}
